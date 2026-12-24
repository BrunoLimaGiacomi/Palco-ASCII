using System;
using C = System.ConsoleColor;

namespace Execute.SingAlone_Me_
{
    internal static class Timeline
    {
        // Local stage props only. Freeze at launch so a seek repeats the gag.
        private static readonly int Threads = Environment.ProcessorCount;
        private static readonly int Hour = DateTime.Now.Hour;
        private static readonly int Bits = Environment.Is64BitOperatingSystem ? 64 : 32;

        private static string Aside(double t)
        {
            if (t >= 7.19 && t < 10.90)
                return "cpu.threads = " + Threads + "  // " + Threads + " jeitos de pensar em voce";
            if (t >= 12.47 && t < 16.04)
                return "clock.hour = " + Hour + (Hour < 6 ? "  // dormir tambem e uma opcao" :
                    Hour >= 22 ? "  // so mais uma musica, ne?" : "  // pausando a produtividade...");
            if (t >= 40.36 && t < 44)
                return "os.bits = " + Bits + "  // saudade ainda causa overflow";
            if (t >= 113 && t < 118)
                return "repair(heart, " + Threads + " threads)  // faltou voce";
            return "";
        }

        public const double Duration = 212.375;
        public static void Render(Stage stage, double t, bool preview, double level = -1)
        {
            stage.Clear();
            t = Math.Max(0, t);
            Cue[] score = Lyrics.Score;
            int index = 0;
            while (index+1 < score.Length && score[index+1].At <= t) index++;
            Cue cue = score[index];
            double elapsed = t - cue.At;
            double next = index+1 < score.Length ? score[index+1].At : Duration;
            double progress = Math.Min(1, elapsed/(next-cue.At));
            if (level < 0) level = .4 + .6*Math.Pow(Math.Cos((t-.27)*Math.PI*130/60), 6);
            if (cue.Scene == Scene.Archive) Illustrations.Draw(stage, cue, t, progress, level);
            else
            {
                int first = index, last = index;
                while (first > 0 && score[first-1].Scene == cue.Scene) first--;
                while (last+1 < score.Length && score[last+1].Scene == cue.Scene) last++;
                double end = last+1 < score.Length ? score[last+1].At : Duration;
                double age = t-score[first].At;
                Scenes.Draw(stage, cue.Scene, t, age, Math.Min(1, age/(end-score[first].At)), level);
            }

            int w = stage.Width, h = stage.Height;
            bool fatal = cue.Scene == Scene.Fault || cue.Scene == Scene.Execute || cue.Scene == Scene.Final;
            C accent = fatal ? C.Red : C.Cyan;
            stage.Text(1, 0, "Mili  //  world.execute(me);", accent);
            string time = TimeSpan.FromSeconds(t).ToString(@"mm\:ss");
            string right = (preview && w >= 52 ? "PREVIEW  " : "") + time;
            stage.Text(w-right.Length-1, 0, right, C.Gray);
            string aside = Aside(t);
            if (aside.Length > 0 && aside.Length <= w-2)
                stage.Center(h-3, aside, C.Magenta);
            string command = cue.Command;
            if (cue.Scene == Scene.Execute)
                command += "  //  " + (Scenes.Strike(t)+1).ToString("00") + " / 12";
            if (command.Length+4 > w) command = command.Substring(0, w-7) + "...";
            stage.Center(h-4, "> " + command, fatal ? C.Yellow : C.Green);
            string line = cue.Caption;
            if (line.Length == 0 && cue.Art == "generatingWorld1")
                line = "Generating world   " + (int)Math.Round(100*progress) + "%";
            int split = line.Length > w-2 ? line.LastIndexOf(' ', w-2) : -1;
            bool typewriter = cue.Scene == Scene.Archive && cue.Art != "generatingWorld1";
            int count = typewriter ? Math.Min(line.Length, 1+(int)(line.Length*progress*2.7)) : line.Length;
            line = line.Substring(0, count).PadRight(line.Length);
            if (split > 0)
            {
                stage.Center(h-3, line.Substring(0, split), C.White);
                stage.Center(h-2, line.Substring(split+1), C.White);
            }
            else stage.Center(h-2, line, C.White);
            int head = (int)(Math.Min(1,t/Duration)*(w-3));
            for (int i = 0; i < w-2; i++)
                stage.Put(i+1, h-1, i == head ? '>' : i < head ? '=' : '-', i <= head ? accent : C.DarkGray);
        }
    }
}
