using System;
using System.IO;
using System.IO.Compression;
using C=System.ConsoleColor;

namespace WorldSearch
{
    // The score is sampled in character space. Decode at most one second on a seek.
    internal static class Art
    {
        private const int W=144,H=36,Fps=12;
        private static readonly byte[] Cells=new byte[W*H*Fps*2];
        private static int[] offsets;
        private static string file;
        private static int loaded=-1;

        public static void Open(string path)
        {
            file=path;
            loaded=-1;
            using(var r=new BinaryReader(File.OpenRead(path)))
            {
                if(r.ReadInt32()!=W || r.ReadInt32()!=H || r.ReadInt32()!=Fps)
                    throw new InvalidDataException("Unsupported stage format.");
                int count=r.ReadInt32();
                if(count!=(int)Program.Duration+1)throw new InvalidDataException("Wrong stage duration.");
                offsets=new int[count+1];
                for(int i=0;i<=count;i++)offsets[i]=r.ReadInt32();
            }
        }

        static void Load(int second)
        {
            if(loaded==second)return;
            using(var stream=File.OpenRead(file))
            {
                stream.Position=offsets[second];
                using(var gzip=new GZipStream(stream,CompressionMode.Decompress))
                {
                    int pos=0;
                    while(pos<Cells.Length)
                    {
                        int n=gzip.Read(Cells,pos,Cells.Length-pos);
                        if(n==0)throw new EndOfStreamException();
                        pos+=n;
                    }
                }
            }
            loaded=second;
        }

        public static void Draw(Stage s,string key,double t,double progress,double level)
        {
            int second=(int)t;
            Load(second);
            int frame=(int)((t-second)*Fps)*W*H*2;
            int h=s.Height-5,w=s.Width-4;
            // Preserve character aspect on tall terminals and crop the far edges on narrow ones.
            int rows=Math.Min(h,Math.Max(8,w/3));
            int cols=Math.Min(w,rows*5);
            int span=Math.Min(W,Math.Max(98,cols*H/rows));
            for(int y=0;y<rows;y++)
            {
                int sy=(2*y+1)*H/(2*rows);
                for(int x=0;x<cols;x++)
                {
                    int sx=(W-span)/2+(2*x+1)*span/(2*cols);
                    int k=frame+2*(sy*W+sx);
                    if(Cells[k]==32 && rows<H && sy+1<H && Cells[k+2*W]!=32)k+=2*W;
                    if(Cells[k]!=32)s.Put(x+(s.Width-cols)/2,1+y+(h-rows)/2,(char)Cells[k],(C)Cells[k+1]);
                }
            }
            int meters=(int)(h*.47*level);
            for(int y=-meters;y<=meters;y++)
            {
                C ink=Math.Abs(y)==meters?C.White:Math.Abs(y)>meters*.6?C.Magenta:C.Cyan;
                s.Put(0,1+h/2+y,'=',ink);
                s.Put(s.Width-1,1+h/2+y,'=',ink);
            }
        }
    }
}