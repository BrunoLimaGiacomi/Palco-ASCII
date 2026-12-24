using System;
using Execute.SingAlone_Me_;

internal static class ScoreTest
{
    static void Check(bool ok, string message)
    {
        if (!ok) throw new Exception(message);
    }

    static void CheckIllustration(Stage stage, double time)
    {
        Timeline.Render(stage, time, true);
        string before = stage.ToString();
        int stride = stage.Width + Environment.NewLine.Length;
        int length = stride*(stage.Height-5);
        var colors = new System.Collections.Generic.HashSet<ConsoleColor>();
        for (int y = 1; y < stage.Height-4; y++)
            for (int x = 0; x < stage.Width; x++)
                if (before[y*stride+x] != ' ') colors.Add(stage.InkAt(x,y));
        Check(colors.Count >= 4, "Too few colors at " + time);
        Timeline.Render(stage, time+.45, true);
        Check(before.Substring(stride, length) != stage.ToString().Substring(stride, length),
            "Static illustration at " + time);
    }

    static void Main()
    {
        double last = -1;
        foreach (Cue cue in Lyrics.Score)
        {
            Check(cue.At > last && cue.At < Timeline.Duration, "Invalid timestamp: " + cue.At);
            if (cue.Scene == Scene.Archive) Check(Lyrics.Read(cue.Art).Length > 0, cue.Art);
            last = cue.At;
        }
        int frames = 0;
        foreach (int[] size in new[] { new[] {40,14}, new[] {80,25}, new[] {160,50} })
        {
            var stage = new Stage(size[0], size[1]);
            foreach (double time in new[] { 19.0, 30.2, 34.2, 37.7, 44.8, 51.4, 72.0, 74.4, 78.0, 81.3 })
                CheckIllustration(stage, time);
            string previous = "";
            int stillFrames = 0;
            for (int tick = 0; tick < Timeline.Duration*10; tick++)
            {
                double t = tick/10.0;
                Timeline.Render(stage, t, true);
                string frame = stage.ToString();
                Check(frame.Length == (size[0]+Environment.NewLine.Length)*size[1], "Size at " + t);
                Check(!frame.Contains("\x1b"), "Raw escape at " + t);
                if (t >= 113 && t < 207)
                {
                    int stride = size[0]+Environment.NewLine.Length;
                    string art = frame.Substring(stride, stride*(size[1]-5));
                    Check(art.Trim().Length > 0, "Blank art at " + t);
                    stillFrames = art == previous ? stillFrames+1 : 0;
                    Check(stillFrames < 5, "Frozen at " + t);
                    previous = art;
                }
                frames++;
            }
            Timeline.Render(stage, 113, true);
            string vibration = stage.ToString();
            Check(vibration.Contains("\"sensation\": \"vibration\""), "Missing vibration");
            Timeline.Render(stage, 154, false);
            Check(stage.ToString().Contains("EXECUTION"), "Missing execution");
            Timeline.Render(stage, 113, true);
            Check(stage.ToString() == vibration, "Seek mismatch");
        }
        Console.WriteLine("OK: {0} cues, {1} frames, three terminal sizes", Lyrics.Score.Length, frames);
    }
}
