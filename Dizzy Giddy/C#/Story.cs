using System;
using C = System.ConsoleColor;

namespace WorldSearch
{
    // All positions refer to console cells. Reserve the header and four control rows.
    internal sealed class Story
    {
        readonly Stage s;
        readonly int w,h,x,y;
        readonly double t,p,v;
        const double Turn=2*Math.PI;
        const C White=C.White, Gold=C.Yellow, Blue=C.Cyan, Red=C.Red, Pink=C.Magenta,
            Dim=C.DarkGray, Deep=C.DarkCyan, Green=C.Green;

        internal Story(Stage stage,double time,double progress,double level)
        {
            s=stage; w=s.Width; h=s.Height-5; x=w/2; y=(h+1)/2;
            t=time; p=progress; v=level;
        }

        static int R(double z) { return (int)Math.Round(z); }
        static double Limit(double z) { return Math.Max(0,Math.Min(1,z)); }
        static double Ease(double z) { z=Limit(z); return z*z*(3-2*z); }
        void Dot(int a,int b,char c,C ink)
        {
            if(b>0 && b<=h && a>0 && a<w-1)s.Put(a,b,c,ink);
        }
        void Text(int a,int b,string str,C ink)
        {
            for(int j=0;j<str.Length;j++)Dot(a+j,b,str[j],ink);
        }
        void Row(int a,int b,string str,C ink) { Text(a-str.Length/2,b,str,ink); }
        void Picture(int a,int top,C ink,params string[] lines)
        {
            for(int i=0;i<lines.Length;i++)Row(a,top+i,lines[i],ink);
        }
        void Line(int a,int b,int u,int z,char c,C ink)
        {
            int n=Math.Max(1,Math.Max(Math.Abs(a-u),Math.Abs(b-z)));
            for(int j=0;j<=n;j++)Dot(a+(u-a)*j/n,b+(z-b)*j/n,c,ink);
        }
        void Erase(int a,int b,int r,int depth)
        {
            for(int j=0;j<depth;j++)Row(a,b+j,new string(' ',r*2+1),C.Black);
        }
        void Sky()
        {
            for(int k=0;k<w*h/108;k++)
            {
                int u=(k*97+k*k*11)%w, z=1+(k*53+7*k*k)%Math.Max(3,h*2/3);
                bool flash=Math.Sin(t*2+k*7)>.96;
                Dot(u,z,flash?'+':'.',flash?White:Deep);
            }
        }

        // A scarf with two moving ends identifies the same traveller across cuts.
        void Person(int a,int floor,C scarf,bool walk,bool facingLeft=false,bool shade=false)
        {
            bool stride=walk && Math.Sin(t*8)>0;
            int d=facingLeft?-1:1;
            C edge=shade?C.DarkMagenta:White;
            C coat=shade?C.DarkMagenta:Blue;
            if(h<15)
            {
                Erase(a,floor-5,3,6);
                Picture(a,floor-5,edge,".---.",facingLeft?"(o. )":"( .o)","'---'");
                Row(a,floor-2,"/|#|\\",coat);
                Row(a,floor-1,"/_#_\\",coat);
                Row(a,floor,stride?"/   \\":"|  |",edge);
                Row(a-2*d,floor-3,"~~~==",scarf);
                return;
            }
            Erase(a,floor-10,6,11);
            Picture(a,floor-10,edge,@"  .----.  ",@" /      \ ",
                facingLeft?@" | o o  | ":@" |  o o | ",@"  \____/  ");
            if(shade) Row(a,floor-8,"| @  @ |",Red);
            else if(t%3.8<.15)Row(a,floor-8,"| -  - |",edge);
            Picture(a,floor-5,coat,@"  /|  |\  ",@" / |  | \ ",@"  /    \  ",@" /______\ ");
            Text(a-1,floor-5,"* ",scarf);
            Text(a-1,floor-4,"* ",scarf);
            Row(a,floor-6,"========",scarf);
            for(int k=0;k<8;k++)
                Dot(a-d*(4+k),floor-6+R(Math.Sin(t*4-k*.52)*k/6),'~',scarf);
            Row(a,floor-1,stride?@" /    \ ":@" |  | ",edge);
            Row(a,floor,stride?@"/_    \_":@" |_ |_ ",edge);
        }

        void Pine(int a,int floor,int height,C ink)
        {
            for(int j=0;j<height-2;j++)
            {
                int r=1+(j*2/3)-(j%4==0 && j>0?2:0);
                int z=floor-height+j+1;
                Dot(a-r,z,'/',ink); Dot(a+r,z,'\\',ink);
                if(j%4==3 || j==height-3)
                {
                    for(int u=1;u<r;u++)
                    {
                        Dot(a-u,z,'_',ink);Dot(a+u,z,'_',ink);
                    }
                }
                Dot(a,z,j%3==0?'^':'|',ink);
            }
            Row(a,floor-1,"||",ink); Row(a,floor,"||",ink);
        }

        void Path(int center,int horizon)
        {
            for(int j=horizon;j<=h;j++)
            {
                double z=(j-horizon)/(double)Math.Max(1,h-horizon);
                int r=4+R(w*.29*z*z);
                Dot(center-r,j,'/',Deep); Dot(center+r,j,'\\',Deep);
                if(j%2==0)
                {
                    Text(center-r-4,j,"..,",Dim);Text(center+r+2,j,".,",Dim);
                }
            }
        }

        int Ground { get { return h-Math.Max(1,h/9); } }

        void Forest(double travel)
        {
            Sky();
            int spacing=Math.Max(14,w/5);
            for(int a=spacing/2-(int)travel%spacing; a<w+spacing; a+=spacing)
                Pine(a,Math.Max(5,h/2),Math.Max(5,h*2/5),Dim);
            if(h>=16)
            {
                Erase(w*4/5,1,3,5);
                Picture(w*4/5,1,Gold,@"  .--. ",@" /  .'",@"|  (  ",@" \  '-.",@"  '--' ");
            }
            Line(1,Ground+1,w-2,Ground+1,'_',Deep);
            for(int a=6-(int)(travel*2)%12;a<w;a+=12)Text(a,Ground+1,@",\/,",Deep);
        }

        void Gate()
        {
            Forest(0);
            int f=Ground, a=w*2/3, r=Math.Min(12,w/6), height=Math.Min(17,f-1);
            double close=Ease((p-.64)*3);
            Erase(a,f-height,r+2,height+1);
            for(int j=-r;j<=r;j++)
            {
                int z=f-height+R(3*j*j/(double)(r*r));
                Dot(a+j,z,'=',Gold);
                if(Math.Abs(j)==r)Line(a+j,z+1,a+j,f,'#',Green);
                else if(Math.Abs(j)>=R((r-1)*(1-close)))
                {
                    if(j%2==0)Line(a+j,z+1,a+j,f,'|',Deep);
                    Dot(a+j,f-2,'=',Green);
                }
            }
            Row(a,f-height,"< * >",Gold);
            Person(w/5+R((a-w/5)*Ease((p-.29)*2.8)),f,Gold,p>.29 && p<.65);
            if(close>.93)Row(a,f-2,"[X]",Red);
        }

        void Compass(bool split)
        {
            Sky();
            int a=2*w/3, r=Math.Max(2,Math.Min((h-3)/2,w/9));
            Person(w/4,Ground,Gold,false);
            for(int i=0;i<180;i++)
            {
                double k=i*Turn/180;
                Dot(a+R(2*r*Math.Sin(k)),y-R(r*Math.Cos(k)),'.',Gold);
            }
            Row(a,y-r-1,(!split && p>.5)?"?":"N",Red);
            Row(a,y+r+1,"S",White);Row(a-2*r-2,y,"O",White);Row(a+2*r+2,y,"L",White);
            int n=split && p>.24 ? 2+(int)(p*2) : 1;
            for(int j=0;j<n;j++)
            {
                double angle=(split?Math.Sin(t*15)*.22:p*p*Turn*3)+j*Ease((p-.24)*3)*Turn/n;
                int u=R((2*r-2)*Math.Sin(angle)), z=R((r-1)*Math.Cos(angle));
                if(n==1)Line(a,y,a-u,y+z,'o',Deep);
                Line(a,y,a+u,y-z,'#',j==0?Red:Pink);
                Dot(a+u,y-z,Math.Abs(u)>Math.Abs(z)*2?(u>0?'>':'<'):(z>0?'^':'v'),White);
            }
            Row(a,y,"(@)",Gold);
            if(split && p>.77)Row(a,y," ? ",Red);
        }

        void Sign(int a,bool left)
        {
            int f=Ground, top=Math.Max(1,f-12);
            Erase(a,top,8,f-top+1);
            for(int j=top+2;j<=f;j++)Row(a,j,"||",C.DarkYellow);
            Picture(a,top,Gold,@" _____________ ",left?@"<===          |":@"|          ===>",@" ------------- ");
            Row(a,top+1,"X",Red);
            Row(a,f,@",,||,,",Green);
        }

        void Trail()
        {
            bool again=t>=159;
            double wet=again?Ease(p*1.5):Ease((p-.27)*1.45);
            int f=Ground, a=R(w*(.62+.21*Ease(p*2.3)));
            Sky();
            if(h>=15)Pine(w-5,f,h*2/3,Deep);
            for(int j=0;j<w*h*wet/24;j++)
                Dot(1+(j*113+j*j*5)%w,1+((int)(t*14)+j*37)%h,'/',Deep);
            int n=Math.Min(6,(a-5)/9);
            for(int i=0;i<n;i++)
            {
                int b=a-10-(n-i-1)*9,z=f-(i%2==0?2:Math.Min(7,h/2));
                double mud=Limit(wet*(n+1)-i);
                Erase(b,z-1,3,4);
                if(mud<.7)
                {
                    Picture(b,z-1,mud<.27?Gold:C.DarkYellow,
                        @"    .--.",@"[] (###)",@"    '--'");
                }
                if(mud>.1)Row(b,z+1,@"~.__.~",Deep);
                if(mud>.6)Row(b,z,@" .~~. ",C.Blue);
            }
            Person(a,f,Gold,p<.48);
        }

        void Lantern()
        {
            Sky();
            int f=Ground,a=2*w/3, bottom=f-R(Ease(p*3)*Math.Min(4,h/7));
            if(h<15)bottom=h;
            int high=Math.Min(bottom-1,13);
            Person(w/3,f,Gold,false);
            Picture(a,bottom-high,Gold,@"  .--.  ",@" /    \ ",@" \____/ ",@" /====\ ");
            Row(a,bottom-high+4,"/========\\",Gold);
            for(int j=bottom-high+5;j<bottom;j++)Row(a,j,"|        |",White);
            Row(a,bottom,"'========'",Gold);
            double wind=Ease((p-.32)*3);
            int flame=Math.Min(high-5,Math.Max(1,R((4+v*2+Math.Sin(t*8))*(1-wind*.8))));
            for(int j=1;j<=flame;j++)
                Row(a+R(wind*(j-1)),bottom-j,j==flame?"^":j==1?"(###)":"(#)",j==1?Red:Gold);
            if(wind>0)for(int i=0;i<4;i++)
                Text(a-16+((int)(t*11)+i*3)%7,bottom-i*2-1,"-->",Blue);
        }

        internal void Draw(int scene)
        {
            int f=Ground;
            switch(scene)
            {
                case 0: Gate(); break;
                case 1:
                    Forest(t*3);
                    Person(x,f,Gold,true);
                    for(int j=-1;j<=1;j+=2)Pine(x+j*(x-5)+R(2*Math.Sin(t)),f,h*3/4,Green);
                    break;
                case 2: case 10: Compass(scene==10);break;
                case 3:
                    Forest(t*2);
                    int ghost=R((.14+.27*Ease(p))*w);
                    Person(ghost,f,Pink,true,false,true);
                    Person(3*w/4,f,Gold,true);
                    for(int j=1;j<=R(11*p);j++)Row(ghost-j,f-j/3,"~",Pink);
                    break;
                case 4: case 13:
                    Forest(t*2);
                    double loop=p*(scene==4?3:2);
                    bool left=scene==13 && p>.31 && p<.81;
                    double phase=loop%1;
                    int post=R(w*(.88-.72*phase));
                    if(scene==13 && p>.31 && p<.5)post=R(w*(.43+.41*Ease((p-.31)/.19)));
                    if(scene==13 && p>=.5)post=R(w*(.84-.65*Ease((p-.5)*2)));
                    Sign(post,left);
                    Person(x,f,Gold,true,left);
                    break;
                case 5:
                    Forest(0);
                    Person(R(w*(.24+Ease(p)*.27)),f,Gold,p<.59);
                    for(int j=0;j<7;j++)
                    {
                        if(p>.49+j*.062)continue;
                        int a=R(w*(.6+j*.05)), z=y+R(Math.Sin(t*2+j)*h*.19);
                        Row(a,z,Math.Sin(t*5+j)+v>.65?"-*-" : "*",Gold);
                    }
                    break;
                case 6:Trail();break;
                case 7:
                    Forest(0);
                    Person(x,f,Gold,false);
                    int size=h<15?6:11;
                    for(int i=0;i<size;i++)
                    {
                        double drift=Limit(p*1.16-i*.055);
                        if(drift>0)
                        {
                            Erase(x-3,f-i,9,1);
                            for(int j=0;j<6;j++)
                                Dot(x-5+j*2+R(w*drift*(.31+.08*j)),f-i-R(drift*(2+(j*5+i)%7)),
                                    drift<.6?'*':'.',i==size-5?Gold:Blue);
                        }
                    }
                    break;
                case 8:Lantern();break;
                case 9:
                    Forest(0);
                    Person(x,f,Gold,false);
                    for(int j=-1;j<=1;j+=2)
                    {
                        int start=x+j*(w/3);
                        for(int i=0;i<R((w/3+5)*Ease(p*1.6));i++)
                        {
                            int a=start-j*i,b=f-R(1.3*Math.Sin(i*.58)+p*3*i/(w/3));
                            Dot(a,b,i%6==2?'^':'~',i%6==2?Red:Green);
                        }
                    }
                    if(p>.5)Row(x,f-2,"<~^~~^~~^~>",Green);
                    if(p>.77)Row(x,f-3,"<^~^~^~^>",Red);
                    break;
                case 11:case 12:
                    Sky();
                    bool opening=scene==12;
                    double gap=opening?Ease((p-.17)*2.6):1-Ease(p);
                    Path(x,h/2);
                    int span=R(1+gap*w*.12);
                    if(opening)
                    {
                        for(int j=1;j<=f;j++)
                        {
                            int r=R(span*j/(double)f);
                            Dot(x-r,j,'/',Gold); Dot(x+r,j,'\\',Gold);
                        }
                        Row(x,2,"\\ | /",Gold); Row(x,3,"--*--",White);
                    }
                    for(int d=-1;d<=1;d+=2)
                    {
                        int edge=span+Math.Max(10,h/2);
                        if(edge+18<x)Pine(x+d*(edge+18),f-3,h/2,Deep);
                        Pine(x+d*edge,f,h-2,Green);
                    }
                    Person(opening?x-R((1-Ease((p-.4)*2.7))*w*.23):x,f,Gold,opening && p>.4 && p<.77);
                    break;
            }
        }
    }
}