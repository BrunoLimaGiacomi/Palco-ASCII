using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Globalization;
using System.IO;
using System.Text;
using System.Threading;
using NAudio.Wave;

namespace WorldSearch
{
    internal sealed class Cue
    {
        public double At; public string Key; public string Command, Action;
        public double GroupStart; public double GroupEnd;
    }

    internal static class Program
    {
        internal static bool Original;
        internal static double Duration;
        internal static string Title, Track;
        internal static void Select(string key)
        {
            Track = key;
            switch (key)
            {
                case "palette": Title = "Palette of Passion"; Duration = 230.677; break;
                case "dilemma": Title = "DiLeMMa"; Duration = 266.924; break;
                case "resist": Title = "RESIST-IST"; Duration = 192.387; break;
                case "dizzy": Title = "Dizzy Giddy"; Duration = 187.14; break;
                default: throw new ArgumentException("Use palette, dilemma, resist or dizzy.");
            }
            score = LoadScore(Path.Combine(Folder, key+".tsv"));
            Art.Open(Path.Combine(Folder,"stage.bin"));
        }
        internal static string Folder
        {
            get
            {
                string here=AppDomain.CurrentDomain.BaseDirectory;
                return here;
            }
        }
        private static volatile bool quitting;
        internal static List<Cue> score;

        private static int Main(string[] args)
        {
            try
            {
                Console.OutputEncoding = new UTF8Encoding(false);
                Select(args.Length == 0 ? "" : args[0]);
                bool preview = false, frame = false, fromSet = false;
                double from = 0;
                for (int i = 1; i < args.Length; i++)
                {
                    if (args[i] == "--preview") preview = true;
                    else if (args[i] == "--from" || args[i] == "--frame")
                    {
                        if (++i == args.Length) throw new ArgumentException("Missing seconds for " + args[i - 1]);
                        from = Seconds(args[i]); fromSet = true; frame = args[i - 1] == "--frame";
                    }
                    else if (args[i] == "--original") Original = true;
                    else if (args[i] == "--help") { Help(); return 0; }
                    else throw new ArgumentException("Unexpected argument: " + args[i]);
                }
                if (from < 0 || from > Duration) throw new ArgumentException("Seconds must be between 0 and " + Duration.ToString("0.###", CultureInfo.InvariantCulture));
                if (frame)
                {
                    Stage text = new Stage(96, 28); Render(text, from, 0, false, true); Console.Write(text.ToString()); return 0;
                }
                string music = Path.Combine(AppDomain.CurrentDomain.BaseDirectory, Title+".mp3");
                string projectTrack = Path.Combine(Folder, "..", Title+".mp3");
                if (File.Exists(projectTrack)) music = projectTrack;
                if (!File.Exists(music)) preview = true;
                if (Console.IsOutputRedirected) throw new InvalidOperationException("Use --frame seconds for redirected text output.");
                if (!fromSet)
                {
                    Welcome(preview);
                    string line = Console.ReadLine();
                    if (line == null || (line.Trim().Length != 0 && line.Trim() != "run quartet")) return 0;
                }
                Run(music, preview, from);
                return 0;
            }
            catch (Exception error)
            {
                Console.Error.WriteLine("quartet: " + error.Message);
                return 1;
            }
        }

        private static void Help()
        {
            Console.WriteLine("Quartet.exe TRACK [--preview] [--from seconds]");
            Console.WriteLine("Quartet.exe TRACK --frame seconds  (writes a 96x28 plain-text frame)");
            Console.WriteLine("V alterna o visual. Use --original para iniciar na versao anterior.");
            Console.WriteLine("Space pause/resume; Left/Right seek 5s; J jumps to the finale; Esc exits.");
        }

        private static double Seconds(string value)
        {
            double seconds;
            if (!double.TryParse(value, NumberStyles.Float, CultureInfo.InvariantCulture, out seconds) || double.IsNaN(seconds) || double.IsInfinity(seconds))
                throw new ArgumentException("Expected decimal seconds with a dot.");
            return seconds;
        }

        internal static List<Cue> LoadScore(string path)
        {
            if (!File.Exists(path)) throw new FileNotFoundException("Missing track score", path);
            List<Cue> cues = new List<Cue>();
            foreach (string raw in File.ReadAllLines(path, Encoding.UTF8))
            {
                if (raw.Trim().Length == 0) continue;
                string[] bits = raw.Split(new[] { '\t' }, 4);
                double at;
                if (bits.Length < 3 || !double.TryParse(bits[0], NumberStyles.Float, CultureInfo.InvariantCulture, out at))
                    throw new InvalidDataException("Invalid score row: " + raw);
                if (double.IsNaN(at) || cues.Count > 0 && at <= cues[cues.Count - 1].At) throw new InvalidDataException("track score is not chronological.");
                cues.Add(new Cue { At = at, Key = bits[1], Command = bits[2], Action = bits.Length == 4 ? bits[3] : bits[2] });
            }
            if (cues.Count == 0 || cues[0].At != 0 || cues[cues.Count-1].At >= Duration)
                throw new InvalidDataException("Invalid score duration.");
            for (int i = 0; i < cues.Count; i++)
            {
                int begin = i;
                while (begin > 0 && cues[begin - 1].Key == cues[i].Key) begin--;
                int end = i + 1;
                while (end < cues.Count && cues[end].Key == cues[i].Key) end++;
                cues[i].GroupStart = cues[begin].At;
                cues[i].GroupEnd = end < cues.Count ? cues[end].At : Duration;
            }
            return cues;
        }

        private static void Welcome(bool silent)
        {
            Console.ForegroundColor = ConsoleColor.Cyan;
            Console.WriteLine(Title);
            Console.ForegroundColor = ConsoleColor.DarkGray;
            Console.WriteLine(silent ? "preview --silent" : "load "+Title+".mp3");
            Console.ForegroundColor = ConsoleColor.Magenta;
            Console.WriteLine("V alterna o visual durante a musica");
            Console.Write("run quartet");
            Console.ForegroundColor = ConsoleColor.DarkGray;
            Console.WriteLine("  (ou Enter para tocar)");
            Console.ResetColor(); Console.Write("> ");
        }

        private static void Run(string music, bool preview, double start)
        {
            bool oldCursor = Console.CursorVisible;
            Console.CancelKeyPress += delegate(object sender, ConsoleCancelEventArgs e) { e.Cancel = true; quitting = true; };
            try
            {
                Console.CursorVisible = false; Console.Clear();
                using (Playback track = new Playback(preview ? null : music))
                {
                    track.Seek(start);
                    Play(track);
                }
            }
            finally
            {
                Console.ResetColor();
                Console.SetCursorPosition(0, Console.WindowTop + Console.WindowHeight - 1);
                Console.CursorVisible = oldCursor;
                Console.WriteLine();
            }
        }

        internal sealed class Playback : IDisposable
        {
            private readonly AudioFileReader audio;
            private readonly Stopwatch clock = new Stopwatch();
            private readonly List<double> levels = new List<double>();
            private double offset, peak;
            private WaveOutEvent output;
            public bool Paused { get; private set; }

            public Playback(string path)
            {
                if (path == null) return;
                audio = new AudioFileReader(path);
                // Each entry stores the RMS amplitude of 25 ms of stereo sound.
                float[] block = new float[audio.WaveFormat.SampleRate / 40 * audio.WaveFormat.Channels];
                int n;
                while ((n = audio.Read(block, 0, block.Length)) > 0)
                {
                    double sum = 0;
                    for (int i = 0; i < n; i++) sum += block[i] * block[i];
                    double rms = Math.Sqrt(sum / n);
                    levels.Add(rms);
                    peak = Math.Max(peak, rms);
                }
            }

            public double Level(double time)
            {
                if (audio == null) return .22 + .66 * Math.Pow(Math.Cos((time-.24)*Math.PI/.42857), 8);
                if (levels.Count == 0 || peak == 0) return 0;
                int frame = (int)(time * audio.WaveFormat.SampleRate / (audio.WaveFormat.SampleRate / 40));
                return Math.Min(1, 1.5 * levels[Math.Min(frame, levels.Count - 1)] / peak);
            }

            public double Now
            {
                get
                {
                    if (output == null) return offset + clock.Elapsed.TotalSeconds;
                    // The decoder runs ahead. Only count bytes consumed by the device.
                    return offset + output.GetPosition() / (double)output.OutputWaveFormat.AverageBytesPerSecond;
                }
            }

            public bool Done
            {
                get { return !Paused && output != null && output.PlaybackState == PlaybackState.Stopped; }
            }

            public void Toggle()
            {
                Paused = !Paused;
                if (output != null) { if (Paused) output.Pause(); else output.Play(); }
                else if (Paused) clock.Stop(); else clock.Start();
            }

            public void Seek(double time)
            {
                offset = Math.Max(0, Math.Min(Duration, time));
                clock.Reset();
                if (audio == null) { if (!Paused) clock.Start(); return; }
                // Discard pending buffers, including when jumping while paused.
                if (output != null) { output.Dispose(); output = null; }
                audio.CurrentTime = TimeSpan.FromSeconds(offset);
                output = new WaveOutEvent { DesiredLatency = 90 };
                output.Init(audio);
                if (!Paused) output.Play();
            }

            public void Dispose()
            {
                if (output != null) output.Dispose();
                if (audio != null) audio.Dispose();
            }
        }

        private static void Play(Playback track)
        {
            Stage stage = null;
            while (!quitting && !track.Done)
            {
                double now = track.Now;
                if (now >= Duration) break;
                if (!Console.IsInputRedirected && Console.KeyAvailable)
                {
                    ConsoleKey key = Console.ReadKey(true).Key;
                    if (key == ConsoleKey.Escape) break;
                    if (key == ConsoleKey.Spacebar) track.Toggle();
                    else if (key == ConsoleKey.LeftArrow) track.Seek(now - 5);
                    else if (key == ConsoleKey.RightArrow) track.Seek(now + 5);
                    else if (key == ConsoleKey.V) Original = !Original;
                    else if (key == ConsoleKey.Home) track.Seek(0);
                    else if (key == ConsoleKey.J) track.Seek(score.FindLast(c => c.GroupStart < score[score.Count-1].GroupStart).GroupStart);
                    continue;
                }
                int width = Math.Max(1, Math.Min(160, Console.WindowWidth));
                int height = Math.Max(1, Math.Min(50, Console.WindowHeight));
                if (stage == null || stage.Width != width || stage.Height != height)
                {
                    Console.Clear();
                    stage = new Stage(width, height);
                }
                Render(stage, now, track.Level(now), track.Paused, false);
                stage.Display();
                Thread.Sleep(30);
            }
        }

        internal static void Render(Stage s, double time, double level, bool paused, bool fullCommand)
        {
            s.Clear(); Cue cue = score[0];
            for (int i = 1; i < score.Count && score[i].At <= time; i++) cue = score[i];
            double progress = cue.GroupEnd <= cue.GroupStart ? 1 : Math.Max(0, Math.Min(1, (time - cue.GroupStart) / (cue.GroupEnd - cue.GroupStart)));
            if (s.Height < 14 || s.Width < 40) { s.Center(s.Height / 2, "Resize to 40 x 14", ConsoleColor.Yellow); return; }
            s.Text(1, 0, (s.Width>=58 ? "MYTH & ROID  //  " : "")+Title, ConsoleColor.Cyan);
            string clock = TimeSpan.FromSeconds(Math.Max(0, time)).ToString("mm\\:ss\\.ff", CultureInfo.InvariantCulture) + (s.Width >= 50 ? " / "+TimeSpan.FromSeconds(Duration).ToString("mm\\:ss\\.ff") : "");
            s.Text(Math.Max(1, s.Width - clock.Length - 1), 0, clock, ConsoleColor.DarkCyan);
            level = Math.Max(0, Math.Min(1, level));
            if (Original) Art.Draw(s, cue.Key, time, progress, level);
            else new Story(s, time, progress, level).Draw(int.Parse(cue.Key));
            int ui = s.Height - 4;
            int bars=Original ? Math.Min(s.Width/2-1,36) : -1;
            for(int j=-bars;j<=bars;j++)
            {
                double amp=Math.Abs(Math.Sin(j*.29+time*5)*Math.Cos(j*.14-time*2))*level;
                char glyph=amp>.68?'#':amp>.43?'|':amp>.19?'+':'.';
                s.Put(s.Width/2+j,ui+1,glyph,amp>.54?ConsoleColor.White:ConsoleColor.DarkCyan);
            }
            string controls = paused ? "[PAUSA] Espaco continua  V visual" :
                s.Width >= 56 ? "Espaco pausa   < > 5s   V visual   J final   Esc sai" :
                "Espaco pausa   V visual   Esc sai";
            s.Center(ui+2,controls,ConsoleColor.Gray);
            int pos=(int)(time/Duration*(s.Width-3));
            for(int j=0;j<s.Width-2;j++)
                s.Put(j+1,ui+3,j==pos?'>':j<pos?'=':'-',j<=pos?ConsoleColor.Cyan:ConsoleColor.DarkGray);
        }
    }
}
