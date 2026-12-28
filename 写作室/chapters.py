"""One chapter selector for translations, reference reading and publication."""
import re
import unicodedata


def select_numbers(spec,count):
    if not count:
        raise ValueError('请先添加正文章节')
    if spec=='all':
        return list(range(1,count+1))
    if isinstance(spec,list) and len(spec)<=count*2:
        if all(type(i) is int and 1<=i<=count for i in spec) and spec:
            return sorted(set(spec))
    if isinstance(spec,str) and len(spec)<=100000:
        out=set()
        for part in re.split('[,、]',unicodedata.normalize('NFKC',spec)):
            m=re.fullmatch(r'\s*([0-9]{1,7})(?:\s*[-–—~至]\s*([0-9]{1,7}))?\s*',part)
            if not m:
                break
            lo,hi=int(m[1]),int(m[2] or m[1])
            if not 1<=lo<=hi<=count:
                break
            out.update(range(lo,hi+1))
        else:
            if out:
                return sorted(out)
    raise ValueError('请检查所选章节范围')


def compact(nums):
    segments=[]
    for n in nums:
        if segments and segments[-1][-1]+1==n:
            segments[-1][-1]=n
        else:
            segments.append([n,n])
    return ', '.join(str(a) if a==b else f'{a}-{b}' for a,b in segments)
