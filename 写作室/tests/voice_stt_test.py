"""Offline regressions for the dictation backend.

Run with python -B tests/voice_stt_test.py. Optional local smoke test:
python -B tests/voice_stt_test.py --clip /path/to/a/synthetic.wav --language zh
"""
import argparse
import io
import os
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import voice_stt as stt


def clip(samples=16000):
    return stt._wav(struct.pack('<hh', -400, 400) * (samples // 2))


class VoiceInput(unittest.TestCase):
    def setUp(self):
        overrides = {k: '' for k in ('XINGJIAN_ASR_MODEL', 'XINGJIAN_ASR_LIB', 'XINGJIAN_ASR_CUDA',
                                      'XINGJIAN_ASR_PYTHON', 'XINGJIAN_WHISPER_CLI', 'XINGJIAN_ASR_DISABLED')}
        self.enterContext(patch.dict(os.environ, **overrides))
        self.enterContext(patch.object(stt, '_ffmpeg', return_value=''))
        self.enterContext(patch.object(stt, '_installed', return_value=['zh']))

    def test_capabilities(self):
        self.assertEqual(stt.availability(), dict(engine='sapi', available=True, compressed=False,
                                                 languages=['zh'], maxBytes=8388608, maxSeconds=60))
        with patch.dict(os.environ, XINGJIAN_ASR_DISABLED='1'):
            self.assertFalse(stt.availability()['available'])
            with self.assertRaises(ValueError):
                stt.transcribe(clip(), 'zh')
        with patch.dict(os.environ, XINGJIAN_ASR_MODEL='relative/location'):
            self.assertFalse(stt.availability()['available'])
        with patch.object(stt, '_installed', return_value=[]):
            self.assertFalse(stt.availability()['available'])

    def test_fixed_pcm(self):
        with patch.object(stt, '_windows', return_value='  这句话再短些。 ') as recognize:
            self.assertEqual(stt.transcribe(clip(), 'zh'), '这句话再短些。')
            pcm, lang = recognize.call_args.args
            self.assertEqual((len(pcm), lang), (32000, 'zh'))
            self.assertEqual(stt._wav(pcm), clip())
        self.assertEqual(len(stt._pcm(clip(60 * 16000))), 60 * 32000)
        with patch.object(stt, '_windows', return_value=''):
            with self.assertRaises(ValueError):
                stt.transcribe(clip(), 'zh')

    def test_reject_before_recognizer(self):
        with patch.object(stt, '_windows', side_effect=AssertionError('unexpected call')):
            for data in (b'', bytes(5000), clip(350), clip(61 * 16000), clip()[:-16],
                         stt._wav(bytes(32000)), b'#EXTM3U\n#EXT-X-KEY:URI=file:///example',
                         b'ID3' + bytes(4000), bytes(stt._MAX_BYTES + 1)):
                with self.subTest(size=len(data)), self.assertRaises(ValueError):
                    stt.transcribe(data, 'zh')
            for lang in (None, [], 'other', 'en', 'zh-CN;test'):
                with self.assertRaises(ValueError):
                    stt.transcribe(clip(), lang)
        with stt._busy:
            with self.assertRaisesRegex(ValueError, '另一段'):
                stt.transcribe(clip(), 'zh')

    def test_ffmpeg(self):
        with patch.object(stt, '_ffmpeg', return_value='stub'), patch.object(subprocess, 'run') as run:
            run.return_value = subprocess.CompletedProcess([], 0, stdout=stt._pcm(clip()))
            for prefix in [b'ID3', b'\x1aE\xdf\xa3', b'OggS', b'....ftyp', b'#!AMR']:
                raw = prefix + bytes(2048)
                self.assertEqual(len(stt._pcm(raw)), 32000)
                cmd = run.call_args.args[0]
                self.assertEqual(cmd[cmd.index('-protocol_whitelist') + 1], 'pipe,cache')
                self.assertIn(cmd[cmd.index('-i') + 1], {'pipe:0', 'cache:pipe:0'})
                self.assertEqual(run.call_args.kwargs['input'], raw)
            run.reset_mock()
            with self.assertRaises(ValueError):
                stt._pcm(b'not valid recording format')
            self.assertFalse(run.called)
            run.return_value = subprocess.CompletedProcess([], 0, stdout=bytes(stt._LIMIT + 2))
            with self.assertRaises(ValueError):
                stt._pcm(b'ID3' + bytes(512))

    def test_cpp_temporary_cleanup(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / 'local.bin'
            path.touch()
            dirs = []
            def local(cmd, **args):
                tmp = Path(args['cwd'])
                dirs.append(tmp)
                self.assertEqual((tmp / 'input.wav').read_bytes(), clip())
                (tmp / 'text.txt').write_text('原文保留。', 'utf-8')
                return subprocess.CompletedProcess([], 0)
            with patch.dict(os.environ, XINGJIAN_ASR_MODEL=str(path), XINGJIAN_WHISPER_CLI=sys.executable):
                with patch.object(subprocess, 'run', side_effect=local):
                    self.assertEqual(stt.transcribe(clip(), 'zh'), '原文保留。')
                self.assertTrue(all(not d.exists() for d in dirs))

    def test_explicit_gpu_fallback(self):
        with patch.dict(os.environ, XINGJIAN_ASR_CUDA='cuda', XINGJIAN_ASR_AUTO_CPU='1'), \
             patch.object(stt, '_cpu_for', None), \
             patch.object(stt, '_recognize', side_effect=[ValueError(), '第一句', '第二句']) as run:
            self.assertEqual(stt._fast(b'one', 'zh'), '第一句')
            self.assertEqual(stt._fast(b'two', 'zh'), '第二句')
            self.assertEqual([c.args[-1][-1] for c in run.call_args_list], ['cuda', '', ''])
            self.assertEqual([c.args[0] for c in run.call_args_list], [b'one', b'one', b'two'])
            self.assertEqual(os.environ['XINGJIAN_ASR_CUDA'], 'cuda')

    def test_no_detail_leak(self):
        with patch.object(stt, '_windows', side_effect=FileNotFoundError('/private/path')):
            with self.assertRaises(ValueError) as caught:
                stt.transcribe(clip(), 'zh')
            self.assertNotIn('/private/path', str(caught.exception))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--clip', type=Path)
    parser.add_argument('--language', choices=('zh','en','ja'), default='zh')
    args, remaining = parser.parse_known_args()
    if args.clip:
        print(stt.availability())
        try:
            raw = args.clip.read_bytes()
            for n in (1, 2):
                start = time.monotonic()
                result = stt.transcribe(raw, args.language)
                print(n, round(time.monotonic() - start, 2), 'seconds', len(result), 'characters')
        finally:
            stt._stop()
    else:
        unittest.main(argv=[sys.argv[0], *remaining])
