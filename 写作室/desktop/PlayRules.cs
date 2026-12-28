using System;
using System.Collections.Generic;
using System.IO;
using System.Text;
using System.Web.Script.Serialization;

namespace DeskWriter
{
    internal sealed class PlayDrop
    {
        internal double X, Y;
        internal bool Ink;
        internal double Born, Flight;
    }

    // Simulation owns no timer. The window suspends it by not calling Tick.
    // Every coordinate is a fraction of the play field, independent of DPI.
    internal sealed class PlayRound
    {
        internal const double Rail = .88, HalfBasket = .12;
        internal readonly int Game;
        internal int Score, Combo, BestCombo, Hits, Misses;
        internal double Elapsed;
        internal bool Done;
        internal double TimeLeft { get { return Game == 1 ? 0 : Math.Max(0, 30 - Elapsed); } }
        internal int Stars
        {
            get
            {
                if (Game == 1) return Completed >= 5 ? 3 : Completed >= 3 ? 2 : Completed >= 1 ? 1 : 0;
                return Score >= (Game == 0 ? 280 : 260) ? 3 :
                       Score >= (Game == 0 ? 160 : 150) ? 2 : Score >= 60 ? 1 : 0;
            }
        }
        internal int LastHit = -1, LastDelta, EventId;
        internal double EventAge = 10, LastX = .5;
        internal bool LastGood;
        internal bool Counted, Saved;

        internal double Basket = .5;
        internal readonly List<PlayDrop> Drops = new List<PlayDrop>();
        internal readonly int[] Cells = new int[9];
        internal readonly double[] Life = new double[9];
        private readonly double[] lifetime = new double[9];
        private double nextSpawn;
        private int previousCell = -1, untilInk = 3;
        private readonly Random random;

        internal readonly List<int> Sequence = new List<int>();
        internal int Level = 1, Progress, Flash = -1, Completed;
        internal bool Showing, RetryLeft = true;
        internal bool CanReplay { get { return Game == 1 && !Done && !Showing && !replayed; } }
        private bool replayed;
        private int startScore, startHits, startCombo;
        private double revealTime;

        internal PlayRound(int game) : this(game, Guid.NewGuid().GetHashCode()) { }

        internal PlayRound(int game, int seed)
        {
            if (game < 0 || game > 2) throw new ArgumentOutOfRangeException("game");
            random = new Random(seed);
            Game = game;
            if (game == 1)
            {
                for (int i = 0; i < 3; ++i) AddTea();
                Reveal(.42);
            }
            else Spawn();
        }

        internal void Move(double x)
        {
            if (Game == 0 && !Done && !double.IsNaN(x) && !double.IsInfinity(x))
                Basket = Math.Max(HalfBasket, Math.Min(1 - HalfBasket, x));
        }

        private void Feedback(int index, bool good, int scoreBefore)
        {
            LastHit = index;
            LastGood = good;
            LastDelta = Score - scoreBefore;
            EventId++;
            EventAge = 0;
        }

        private void Hit(int index)
        {
            int before = Score;
            Hits++;
            Combo++;
            BestCombo = Math.Max(BestCombo, Combo);
            Score += 10 + Math.Min(3, Combo / 3) * 2;
            Feedback(index, true, before);
        }

        private void Miss(int index, bool penalty)
        {
            int before = Score;
            Combo = 0;
            Misses++;
            if (penalty) Score = Math.Max(0, Score - 5);
            Feedback(index, false, before);
        }

        // Draw one of the other n-1 positions without a retry loop.
        private int Different(int n, int last)
        {
            if (last < 0) return random.Next(n);
            int value = random.Next(n - 1);
            return value >= last ? value + 1 : value;
        }

        private void AddTea()
        {
            Sequence.Add(Different(4, Sequence.Count == 0 ? -1 : Sequence[Sequence.Count - 1]));
        }

        private void Reveal(double lead)
        {
            Showing = true;
            revealTime = -lead;
            Progress = 0;
            Flash = -1;
            startScore = Score;
            startHits = Hits;
            startCombo = Combo;
        }

        internal void Replay()
        {
            if (!CanReplay) return;
            // Replaying cannot farm points by reproducing just the first few items.
            Score = startScore;
            Hits = startHits;
            Combo = startCombo;
            replayed = true;
            Reveal(.36);
        }

        private void Tea(int index)
        {
            if (Showing || index < 0 || index > 3) return;
            if (Sequence[Progress] != index)
            {
                int before = Score;
                Score = startScore;
                Hits = startHits;
                Miss(index, true);
                LastDelta = Score - before;
                if (RetryLeft)
                {
                    RetryLeft = false;
                    Reveal(.8);
                }
                else
                {
                    Flash = -1;
                    Done = true;
                }
                return;
            }

            Hit(index);
            Flash = index;
            if (++Progress < Sequence.Count) return;
            Completed++;
            if (Completed == 5) { Done = true; return; }
            Level++;
            RetryLeft = true;
            replayed = false;
            AddTea();
            Reveal(.85);
        }

        private void AnimateTea(double seconds)
        {
            if (!Showing)
            {
                if (EventAge >= .2) Flash = -1;
                return;
            }
            revealTime += seconds;
            if (revealTime < 0) return;
            double beat = .72 - (Level - 1) * .035;
            if (revealTime >= beat * Sequence.Count)
            {
                Showing = false;
                Flash = -1;
                return;
            }
            int index = Math.Min(Sequence.Count - 1, (int)(revealTime / beat));
            Flash = revealTime - index * beat < beat * .72 ? Sequence[index] : -1;
        }

        private void Spawn()
        {
            double t = Elapsed / 30;
            bool ink = untilInk == 0;
            untilInk = ink ? random.Next(2, 5) : untilInk - 1;
            if (Game == 0)
            {
                double flight = 1.98 - .78 * t;
                if (Elapsed + flight > 30) { nextSpawn = 31; return; }
                double x = .10 + .80 * random.NextDouble();
                // Avoid an ink drop and a crystal travelling in the same lane.
                if (Drops.Count != 0)
                {
                    PlayDrop last = Drops[Drops.Count - 1];
                    if ((last.Ink || ink) && Math.Abs(x - last.X) < .24)
                        x = x < .5 ? x + .36 : x - .36;
                }
                Drops.Add(new PlayDrop { X = x, Y = .025, Ink = ink, Born = Elapsed, Flight = flight });
                nextSpawn += .77 - .29 * t;
            }
            else
            {
                if (Elapsed + 1.58 - .67 * t >= 30) { nextSpawn = 31; return; }
                int cell = Different(9, previousCell);
                while (Cells[cell] != 0) cell = (cell + 1) % 9;
                Cells[cell] = ink ? 2 : 1;
                Life[cell] = 1;
                lifetime[cell] = 1.58 - .67 * t;
                previousCell = cell;
                nextSpawn += .80 - .32 * t;
            }
        }

        private void Crystals()
        {
            // Process rail crossings oldest first. A dropped frame may contain two.
            for (int i = 0; i < Drops.Count; ++i)
            {
                PlayDrop d = Drops[i];
                double p = (Elapsed - d.Born) / d.Flight;
                d.Y = .025 + (Rail - .025) * p * (.64 + .36 * p);
                if (p < 1) continue;
                bool caught = Math.Abs(d.X - Basket) <= HalfBasket;
                if (caught || !d.Ink)
                {
                    LastX = d.X;
                    if (caught && !d.Ink) Hit(-1);
                    else Miss(-1, d.Ink);
                }
                Drops.RemoveAt(i--);
            }
        }

        private void StarsTick(double seconds)
        {
            for (int cell = 0; cell < Cells.Length; ++cell)
            {
                if (Cells[cell] == 0) continue;
                Life[cell] = Math.Max(0, Life[cell] - seconds / lifetime[cell]);
                if (Life[cell] > 0) continue;
                if (Cells[cell] == 1) Miss(cell, false);
                Cells[cell] = 0;
            }
        }

        internal void Tap(int index)
        {
            if (Done) return;
            if (Game == 1) Tea(index);
            if (Game != 2 || index < 0 || index >= Cells.Length) return;
            if (Cells[index] == 1) Hit(index);
            else Miss(index, Cells[index] == 2);
            Cells[index] = 0;
            Life[index] = 0;
        }

        internal void Tick(double seconds)
        {
            if (Done || seconds <= 0 || double.IsInfinity(seconds) || double.IsNaN(seconds)) return;
            if (Game == 1)
            {
                EventAge += seconds;
                Elapsed += seconds;
                AnimateTea(seconds);
                return;
            }

            // Process spawn boundaries in timestamp order, even across dropped frames.
            double end = Math.Min(30, Elapsed + seconds);
            if (end > 30 - 1e-8) end = 30;
            while (Elapsed < end)
            {
                double cursor = Math.Min(nextSpawn, end);
                double dt = cursor - Elapsed;
                Elapsed = cursor;
                EventAge += dt;
                if (Game == 0) Crystals();
                else StarsTick(dt);
                if (Elapsed >= nextSpawn) Spawn();
            }
            Done = Elapsed >= 30;
        }

        private static void Check(bool ok, string message)
        {
            if (!ok) throw new InvalidOperationException("Play rules: " + message);
        }

        internal static void SelfTest()
        {
            PlayRound tea = new PlayRound(1, 17);
            tea.Tap(tea.Sequence[0]);
            Check(tea.Showing && !tea.CanReplay && tea.Progress == 0, "tea demonstration blocks taps");
            tea.Tick(.5);
            Check(tea.Flash == tea.Sequence[0], "first clue");
            tea.Tick(5);
            tea.Tap(tea.Sequence[0]);
            tea.Replay();
            Check(tea.Showing && tea.Score == 0 && tea.Hits == 0 && !tea.CanReplay, "no replay farming");
            tea.Tick(5);
            tea.Tap((tea.Sequence[0] + 1) % 4);
            Check(tea.Showing && !tea.RetryLeft && !tea.Done && !tea.LastGood, "tea auto retry");
            for (int level = 1; level <= 5; ++level)
            {
                Check(tea.Sequence.Count == level + 2 && tea.Level == level, "tea length");
                tea.Tick(8);
                int[] order = tea.Sequence.ToArray();
                foreach (int index in order) tea.Tap(index);
                Check(tea.Completed == level && (tea.Done || tea.RetryLeft), "tea level");
            }
            Check(tea.Done && tea.Stars == 3 && tea.Hits == 25 && tea.BestCombo == 25, "tea victory");
            PlayRound lost = new PlayRound(1, 2);
            for (int i = 0; i < 2; ++i)
            {
                lost.Tick(5);
                lost.Tap((lost.Sequence[0] + 1) % 4);
            }
            Check(lost.Done && lost.Score == 0 && lost.Misses == 2, "tea two misses");

            PlayRound catchAll = new PlayRound(0, 72), tapAll = new PlayRound(2, 64);
            Check(catchAll.Drops.Count == 1 && !catchAll.Drops[0].Ink, "first drop");
            for (int i = 0; i < 1800; ++i)
            {
                if (catchAll.Drops.Count > 0)
                {
                    PlayDrop d = catchAll.Drops[0];
                    catchAll.Move(d.Ink ? (d.X < .5 ? 1 : 0) : d.X);
                    Check(catchAll.Basket >= HalfBasket && catchAll.Basket <= 1 - HalfBasket, "basket bounds");
                }
                catchAll.Tick(1.0 / 60);
                for (int k = 0; k < 9; ++k)
                {
                    Check(tapAll.Life[k] >= 0 && tapAll.Life[k] <= 1, "star lifetime");
                    if (tapAll.Cells[k] == 1) tapAll.Tap(k);
                }
                tapAll.Tick(1.0 / 60);
            }
            Check(catchAll.Done && catchAll.Misses == 0 && catchAll.Stars == 3, "crystal victory");
            Check(tapAll.Done && tapAll.Misses == 0 && tapAll.Stars == 3, "star victory");
            int finalScore = tapAll.Score;
            tapAll.Tap(1);
            tapAll.Tick(6);
            Check(tapAll.Score == finalScore && tapAll.TimeLeft == 0, "end locked");
            PlayRound regular = new PlayRound(0, 15), stalled = new PlayRound(0, 15);
            for (int frame = 0; frame < 1800; ++frame) regular.Tick(1.0 / 60);
            stalled.Tick(30);
            Check(regular.Score == stalled.Score && regular.Misses == stalled.Misses, "chronological catches");
            PlayRound sleepy = new PlayRound(2, 64);
            sleepy.Tick(999);
            Check(sleepy.Done && sleepy.Score == 0 && sleepy.Misses == tapAll.Hits, "late frame");
            PlayRound ink = new PlayRound(2, 77);
            ink.Tap(-1);
            ink.Tap(9);
            ink.Tick(double.NaN);
            ink.Tick(-1);
            Check(ink.Misses == 0 && ink.Elapsed == 0, "out of range");
            ink.Tap(Array.IndexOf(ink.Cells, 1));
            ink.Tick(2.40);
            ink.Tap(Array.IndexOf(ink.Cells, 2));
            Check(ink.Score == 5 && ink.Combo == 0 && ink.LastDelta == -5, "ink penalty");

            string dir = Path.Combine(Path.GetTempPath(), "desk-play-" + Guid.NewGuid().ToString("N"));
            string path = Path.Combine(dir, "games.json");
            try
            {
                PlayBook a = new PlayBook(path), b = new PlayBook(path);
                Check(!File.Exists(path), "no writes on start");
                Check(a.Finish("GPT", catchAll) && a.Finish("GPT", catchAll), "idempotent finish");
                Check(b.Finish("Claude", tea) && b.Finish("Claude", lost), "shared scores");
                PlayBook saved = new PlayBook(path);
                Check(saved.Best("GPT", 0) == catchAll.Score && saved.Plays("GPT", 0) == 1, "stored best");
                Check(saved.Plays("Claude", 1) == 2 && saved.Stars("Claude", 1) == 3 &&
                      saved.Best("Claude", 1) == tea.Score && saved.Plays("Gemini", 0) == 0, "separate records");
                File.WriteAllText(path, "{bad");
                PlayBook broken = new PlayBook(path);
                Check(!broken.Finish("Gemini", tapAll) && broken.Best("Gemini", 2) == tapAll.Score &&
                      File.ReadAllText(path) == "{bad", "bad file stays intact");
                PlayBook blocked = new PlayBook(Path.Combine(path, "nested.json"));
                Check(!blocked.Finish("Local", sleepy) && blocked.Plays("Local", 2) == 1, "unwritable folder");
            }
            finally
            {
                if (File.Exists(path)) File.Delete(path);
                if (Directory.Exists(dir)) Directory.Delete(dir, false);
            }
        }
    }

    // Immutable slot order: GPT, Claude, Gemini, Local; three games per actor.
    // No account, manuscript identifiers or gameplay history are persisted.
    internal sealed class PlayBook
    {
        private const int Slots = 12;
        private readonly string file;
        private readonly int[] pending = new int[Slots];
        private readonly Record memory = new Record();
        private sealed class Record
        {
            public int Version;
            public int[] Score, Stars, Plays;
            public Record()
            {
                Version = 1;
                Score = new int[Slots];
                Stars = new int[Slots];
                Plays = new int[Slots];
            }
        }

        private static int Slot(string actor, int game)
        {
            if (game < 0 || game > 2) throw new ArgumentOutOfRangeException("game");
            return (actor == "GPT" ? 0 : actor == "Claude" ? 3 : actor == "Gemini" ? 6 : 9) + game;
        }

        internal int Total(string actor) { return Stars(actor,0) + Stars(actor,1) + Stars(actor,2); }
        internal int Best(string actor, int game) { return memory.Score[Slot(actor, game)]; }
        internal int Stars(string actor, int game) { return memory.Stars[Slot(actor, game)]; }
        internal int Plays(string actor, int game) { return memory.Plays[Slot(actor, game)]; }

        internal PlayBook(string file)
        {
            try
            {
                if (String.IsNullOrWhiteSpace(file) || !Path.IsPathRooted(file)) return;
                this.file = Path.GetFullPath(file);
                Record loaded = Read();
                if (loaded != null) memory = loaded;
            }
            catch (Exception) { } // Scores are optional. Keep playing in memory.
        }

        private static JavaScriptSerializer Codec()
        {
            return new JavaScriptSerializer { MaxJsonLength = 4096, RecursionLimit = 5 };
        }

        private Record Read()
        {
            FileInfo f = new FileInfo(file);
            if (!f.Exists) return new Record();
            if (f.Length < 2 || f.Length > 4096 || (f.Attributes & FileAttributes.ReparsePoint) != 0) return null;
            string text = File.ReadAllText(file, Encoding.UTF8);
            if (text.IndexOf("\"Version\"", StringComparison.Ordinal) < 0 ||
                text.IndexOf("\"Score\"", StringComparison.Ordinal) < 0 ||
                text.IndexOf("\"Stars\"", StringComparison.Ordinal) < 0 ||
                text.IndexOf("\"Plays\"", StringComparison.Ordinal) < 0) return null;
            Record r = Codec().Deserialize<Record>(text);
            if (r == null || r.Version != 1 || r.Score == null || r.Stars == null || r.Plays == null ||
                r.Score.Length != Slots || r.Stars.Length != Slots || r.Plays.Length != Slots) return null;
            for (int i = 0; i < Slots; i++)
                if (r.Score[i] < 0 || r.Score[i] > 10000 || r.Plays[i] < 0 || r.Stars[i] < 0 || r.Stars[i] > 3)
                    return null;
            return r;
        }

        private static int Plus(int a, int b) { return (int)Math.Min(Int32.MaxValue, (long)a + b); }

        internal bool Finish(string actor, PlayRound round)
        {
            if (round == null || !round.Done) return false;
            if (round.Counted) return round.Saved;
            round.Counted = true;
            int key = Slot(actor, round.Game);
            memory.Score[key] = Math.Max(memory.Score[key], round.Score);
            memory.Stars[key] = Math.Max(memory.Stars[key], round.Stars);
            memory.Plays[key] = Plus(memory.Plays[key], 1);
            pending[key] = Plus(pending[key], 1);
            if (file == null) return false;
            try
            {
                Directory.CreateDirectory(Path.GetDirectoryName(file));
                // The main pet and optional photo windows can finish independently.
                // Only the writer touches the lock; a busy file leaves pending gains
                // in memory to be merged on the next round.
                using (FileStream gate = new FileStream(file + ".lock", FileMode.CreateNew, FileAccess.Write,
                    FileShare.None, 1, FileOptions.DeleteOnClose))
                {
                    Record latest = Read();
                    if (latest == null) return false;
                    for (int i = 0; i < Slots; ++i)
                    {
                        latest.Score[i] = Math.Max(latest.Score[i], memory.Score[i]);
                        latest.Stars[i] = Math.Max(latest.Stars[i], memory.Stars[i]);
                        latest.Plays[i] = Math.Max(Plus(latest.Plays[i], pending[i]), memory.Plays[i]);
                    }
                    string temp = file + "." + Guid.NewGuid().ToString("N") + ".tmp";
                    try
                    {
                        using (FileStream stream = new FileStream(temp, FileMode.CreateNew, FileAccess.Write, FileShare.None))
                        {
                            byte[] bytes = Encoding.UTF8.GetBytes(Codec().Serialize(latest));
                            stream.Write(bytes, 0, bytes.Length);
                            stream.Flush(true);
                        }
                        if (File.Exists(file)) File.Replace(temp, file, null, true);
                        else File.Move(temp, file);
                    }
                    finally { if (File.Exists(temp)) File.Delete(temp); }
                    Array.Copy(latest.Plays, memory.Plays, Slots);
                    Array.Copy(latest.Score, memory.Score, Slots);
                    Array.Copy(latest.Stars, memory.Stars, Slots);
                    Array.Clear(pending, 0, Slots);
                    round.Saved = true;
                }
            }
            catch (Exception) { return false; }
            return true;
        }
    }
}

