using System;
using System.ComponentModel;
using System.Runtime.InteropServices;
using System.Text;

namespace Execute.SingAlone_Me_
{
    // One write per frame. WriteConsoleOutput does not scroll at the last column.
    internal sealed class Stage
    {
        [StructLayout(LayoutKind.Sequential)]
        private struct Cell { public ushort Letter, Ink; }
        [StructLayout(LayoutKind.Sequential)]
        private struct Size { public short X, Y; }
        [StructLayout(LayoutKind.Sequential)]
        private struct Rect { public short Left, Top, Right, Bottom; }

        [DllImport("kernel32.dll")]
        private static extern IntPtr GetStdHandle(int handle);
        [DllImport("kernel32.dll", SetLastError = true)]
        private static extern bool WriteConsoleOutputW(IntPtr output, [In] Cell[] cells,
            Size size, Size source, ref Rect dest);

        private readonly Cell[] cells;
        public readonly int Width, Height, MidX, MidY;
        // Coordinates in the illustration span roughly -40..40 and -10..10.
        private readonly double scale;
        public Stage(int width, int height)
        {
            Width = width;
            Height = height;
            MidX = width / 2;
            MidY = (height - 3) / 2;
            scale = Math.Min((width - 2) / 80.0, (height - 7) / 20.0);
            cells = new Cell[width * height];
        }

        public void Clear()
        {
            for (int i = 0; i < cells.Length; i++)
            {
                cells[i].Letter = ' ';
                cells[i].Ink = 0;
            }
        }

        public void Put(int x, int y, char c, ConsoleColor ink)
        {
            if (x < 0 || x >= Width || y < 0 || y >= Height) return;
            int pos = y * Width + x;
            cells[pos].Letter = c;
            cells[pos].Ink = (ushort)ink;
        }

        internal ConsoleColor InkAt(int x, int y)
        {
            return (ConsoleColor)cells[y*Width+x].Ink;
        }

        public void Text(int x, int y, string label, ConsoleColor ink)
        {
            for (int i = 0; i < label.Length; i++) Put(x + i, y, label[i], ink);
        }

        public void Center(int row, string label, ConsoleColor ink)
        {
            Text((Width - label.Length) / 2, row, label, ink);
        }

        public void Dot(double x, double y, char c, ConsoleColor ink)
        {
            int row = MidY + (int)Math.Round(scale * y);
            if (row > 0 && row < Height - 4)
                Put(MidX + (int)Math.Round(scale * x), row, c, ink);
        }

        public void Label(double x, double y, string label, ConsoleColor ink)
        {
            int row = MidY + (int)Math.Round(scale * y);
            if (row > 0 && row < Height - 4)
                Text(MidX + (int)Math.Round(scale * x) - label.Length / 2, row, label, ink);
        }

        public void Line(double x, double y, double u, double v, char c, ConsoleColor ink)
        {
            int steps = Math.Max(1, (int)Math.Ceiling(scale * Math.Max(Math.Abs(u-x), Math.Abs(v-y))));
            for (int i = 0; i <= steps; i++)
                Dot(x + (u-x)*i/steps, y + (v-y)*i/steps, c, ink);
        }

        public void Display()
        {
            int x = Console.WindowLeft + Math.Max(0, (Console.WindowWidth - Width) / 2);
            int y = Console.WindowTop + Math.Max(0, (Console.WindowHeight - Height) / 2);
            var dest = new Rect { Left=(short)x, Top=(short)y, Right=(short)(x+Width-1), Bottom=(short)(y+Height-1) };
            var size = new Size { X=(short)Width, Y=(short)Height };
            if (!WriteConsoleOutputW(GetStdHandle(-11), cells, size, new Size(), ref dest))
                throw new Win32Exception(Marshal.GetLastWin32Error());
        }

        public override string ToString()
        {
            var text = new StringBuilder();
            for (int i = 0; i < cells.Length; i++)
            {
                text.Append((char)cells[i].Letter);
                if ((i+1) % Width == 0) text.AppendLine();
            }
            return text.ToString();
        }
    }
}
