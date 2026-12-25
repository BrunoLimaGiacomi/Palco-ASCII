using System;
using System.Diagnostics;
using System.Globalization;
using System.IO;
using System.Threading;
using NAudio.Wave;

namespace Execute.SingAlone_Me_
{
    // WaveOut buffers ahead. Keep a short history indexed by the device clock
    // so the light meters respond to the sound being heard, not the next buffer.
    internal sealed class Signal : ISampleProvider
    {
        private readonly ISampleProvider source;
        private readonly int block;
        private readonly float[] levels = new float[128];
        private int count, position;
        private double energy;
        public WaveFormat WaveFormat { get { return source.WaveFormat; } }

        public Signal(ISampleProvider source)
        {
            this.source = source;
            block = Math.Max(1, WaveFormat.SampleRate/50) * WaveFormat.Channels;
        }

        public int Read(float[] buffer, int offset, int samples)
        {
            int read = source.Read(buffer, offset, samples);
            for (int i = offset; i < offset+read; i++)
            {
                energy += buffer[i]*buffer[i];
                if (++count == block)
                {
                    Volatile.Write(ref levels[position++ % levels.Length], (float)Math.Sqrt(energy/block));
                    energy = 0;
                    count = 0;
                }
            }
            return read;
        }

        public double Level(double seconds)
        {
            int now = (int)(seconds*WaveFormat.SampleRate*WaveFormat.Channels/block);
            double level = 0;
            for (int i = 0; i < 6 && i <= now; i++)
                level = Math.Max(level, Volatile.Read(ref levels[(now-i)%levels.Length]) * (1-i*.13));
            return Math.Min(1, level*2.3);
        }
    }

    internal static class Program
    {
        private static volatile bool quit;

        private static double Seconds(string value)
        {
            double result;
            if (!double.TryParse(value, NumberStyles.Float, CultureInfo.InvariantCulture, out result)
                || double.IsNaN(result) || Math.Abs(result) > 3600)
                throw new ArgumentException("Expected seconds, e.g. 113 or 0.25.");
            return result;
        }

        private static int Main(string[] args)
        {
            try
            {
                string file = null;
                bool preview = false, frame = false;
                double start = 0, offset = 0;
                for (int i = 0; i < args.Length; i++)
                {
                    string arg = args[i];
                    if (arg == "--preview") preview = true;
                    else if (arg == "--help")
                    {
                        Console.WriteLine("Usage: Run.cmd [music.mp3 | --preview] [--from seconds] [--offset seconds]");
                        Console.WriteLine("       Run.cmd --frame seconds");
                        Console.WriteLine("Space: pause/resume   Esc: exit   Positive offset delays the visuals.");
                        return 0;
                    }
                    else if (arg == "--from" || arg == "--frame" || arg == "--offset")
                    {
                        if (++i == args.Length) throw new ArgumentException("Missing seconds for " + arg);
                        if (arg == "--offset") offset = Seconds(args[i]);
                        else
                        {
                            start = Seconds(args[i]);
                            if (start < 0) throw new ArgumentException("Start must be non-negative.");
                            frame = arg == "--frame";
                        }
                    }
                    else if (file == null && !arg.StartsWith("--")) file = arg;
                    else throw new ArgumentException("Unexpected argument: " + arg);
                }
                if (frame)
                {
                    var screen = new Stage(96, 28);
                    Timeline.Render(screen, start, true);
                    Console.Write(screen.ToString());
                    return 0;
                }
                if (file != null && !File.Exists(file)) throw new FileNotFoundException("Audio file not found: " + file);
                if (file == null)
                {
                    file = Path.Combine(AppDomain.CurrentDomain.BaseDirectory, "ghost.mp3");
                    if (!File.Exists(file)) file = "ghost.mp3";
                    if (!File.Exists(file)) preview = true;
                }
                if (Console.IsOutputRedirected)
                    throw new InvalidOperationException("Playback needs a Windows console. Use --frame 113 for text output.");
                if (args.Length == 0)
                {
                    Lyrics.Welcome(preview);
                    Console.WriteLine(preview ? "No ghost.mp3 found. Starting silent preview." : "Mili / world.execute(me);");
                    Console.WriteLine("Enter or run world.exec  |  Space pauses  |  Esc exits");
                    Console.Write("> ");
                    string input = Console.ReadLine();
                    if (input == null || (input.Trim() != "" && input.Trim() != "run world.exec")) return 0;
                }
                bool cursor = Console.CursorVisible;
                Console.CancelKeyPress += delegate(object sender, ConsoleCancelEventArgs e) { e.Cancel = true; quit = true; };
                try
                {
                    Console.CursorVisible = false;
                    Console.Clear();
                    if (preview)
                    {
                        if (start >= Timeline.Duration + offset) throw new ArgumentException("Start is past the preview.");
                        Play(null, null, start, offset);
                    }
                    else
                    {
                        using (var reader = new AudioFileReader(file))
                        using (var output = new WaveOutEvent())
                        {
                            if (start >= reader.TotalTime.TotalSeconds) throw new ArgumentException("Start is past the audio.");
                            reader.CurrentTime = TimeSpan.FromSeconds(start);
                            var signal = new Signal(reader);
                            output.Init(signal);
                            Play(output, signal, reader.CurrentTime.TotalSeconds, offset);
                        }
                    }
                }
                finally
                {
                    Console.CursorVisible = cursor;
                    Console.SetCursorPosition(0, Console.WindowTop + Console.WindowHeight - 1);
                    Console.WriteLine();
                }
                return 0;
            }
            catch (Exception error)
            {
                Console.Error.WriteLine("world.execute(me): " + error.Message);
                Console.Error.WriteLine("Use --help for playback options or --preview to run without music.");
                return 1;
            }
        }

        private static void Play(WaveOutEvent output, Signal signal, double start, double offset)
        {
            bool preview = output == null, paused = false;
            Stage stage = null;
            var timer = Stopwatch.StartNew();
            if (!preview) output.Play();
            while (!quit)
            {
                if (!Console.IsInputRedirected && Console.KeyAvailable)
                {
                    var key = Console.ReadKey(true).Key;
                    if (key == ConsoleKey.Escape) break;
                    if (key == ConsoleKey.Spacebar)
                    {
                        paused = !paused;
                        if (paused) { timer.Stop(); if (!preview) output.Pause(); }
                        else { timer.Start(); if (!preview) output.Play(); }
                    }
                }
                if (!preview && output.PlaybackState == PlaybackState.Stopped) break;
                // The reader can be several buffers ahead of what the listener hears.
                double position = preview ? timer.Elapsed.TotalSeconds
                    : output.GetPosition() / (double)output.OutputWaveFormat.AverageBytesPerSecond;
                double time = start - offset + position;
                if (preview && time >= Timeline.Duration) break;
                int w = Math.Min(160, Console.WindowWidth), h = Math.Min(50, Console.WindowHeight);
                if (w > 0 && h > 0)
                {
                    if (stage == null || stage.Width != w || stage.Height != h)
                    {
                        Console.Clear();
                        stage = new Stage(w, h);
                    }
                    if (w < 40 || h < 14)
                    {
                        stage.Clear();
                        stage.Center(h/2, "Resize to 40 x 14", ConsoleColor.Yellow);
                    }
                    else Timeline.Render(stage, time, preview, preview ? -1 : signal.Level(position));
                    if (paused) stage.Center(0, " [ PAUSED ] ", ConsoleColor.Yellow);
                    stage.Display();
                }
                Thread.Sleep(33);
            }
        }
    }
}
