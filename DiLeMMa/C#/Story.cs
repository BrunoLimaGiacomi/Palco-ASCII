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

        int Floor { get { return h-1; } }

        // The eye, the crown and the stone base stay aligned until the fracture.
        static readonly string[] Statue = {
            @"           /\           ",
            @"  /\      /  \      /\  ",
            @"  \ \_/\_/ /\ \_/\_/ /  ",
            @"   \   *   **   *   /   ",
            @"    [==============]    ",
            @"   .----------------.   ",
            @"  /    .--------.    \  ",
            @" (   <            >   ) ",
            @"  \    '--------'    /  ",
            @"   '---.        .---'   ",
            @"       |  /\/\  |       ",
            @"    ___|  \  /  |___    ",
            @"   /    \  \/  /    \   ",
            @"  /  /   \    /   \  \  ",
            @" /__/_____\__/_____\__\ ",
            @"[======================]"
        };

        void Idol(int a,int top,double fracture,double fall,bool shut,int gaze)
        {
            string[] rows=h<18?new[]{@"\_/\_/\_/",@"[=======]",@" /-----\ ",@"<       >",@" \-----/ ",@"  /| |\  ",@"[=======]"}:Statue;
            int eye=h<18?3:7, mid=rows[0].Length/2;
            int shake=(fracture>0 || t>=132 && t<135.6) && fall<.23?R(Math.Sin(t*16)*(.7+.3*v)):0;
            for(int i=0;i<rows.Length;i++)
            {
                int split=mid+(i%4==0?1:i%4==2?-1:0);
                int gap=R(fall*(mid+3)*(1-i*.028));
                int drop=R(fall*fall*(h-i)*1.25);
                int z=Math.Min(h-1,top+i+drop);
                C ink=i<=eye-3 || i==rows.Length-1?Gold:i>eye+1?C.DarkYellow:White;
                for(int j=0;j<rows[i].Length;j++)
                {
                    int dir=j<split?-1:1;
                    int u=a-mid+j+dir*gap+shake;
                    char c=rows[i][j];
                    if(fall>.42 && (i*13+j)%5<fall*4)continue;
                    if(fracture*rows.Length>i && j==split)Dot(u,z,i%3==0?'\\':'/',Red);
                    else if(c!=' ')Dot(u,z,c,ink);
                }
                if(i==eye && gap==0)
                {
                    Row(a+shake+gaze,z,shut?"-----":"(@)",shut?C.DarkYellow:Red);
                    if(!shut)
                    {
                        Dot(a+shake+gaze,z,'*',White);
                        if(h>=18 && v>.55)
                        {
                            Dot(a+shake-4,z,'>',Red);
                            Dot(a+shake+4,z,'<',Red);
                        }
                    }
                }
            }
            if(fall==0 && h>=18)
            {
                int q=R(3+v*4);
                for(int d=-1;d<=1;d+=2)
                    for(int j=0;j<3;j++)
                        Dot(a+d*(13+q-j),top+eye+(j-1)*2,j==1?'-':'.',C.DarkYellow);
            }
            if(fall>0)
                for(int j=0;j<42*fall;j++)
                {
                    int u=a+R(Math.Sin(j*7)*(mid+9)*fall);
                    int z=Math.Min(h,top+R(((j*13)%17)+fall*fall*h*.7));
                    Dot(u,z,".,#*+"[j%5],j%3==0?Gold:Dim);
                }
        }

        void Pillars()
        {
            for(int d=-1;d<=1;d+=2)
            {
                int a=x+d*(x-6);
                for(int j=3;j<Floor;j++)Row(a,j,"| : |",Dim);
                Picture(a,1,C.DarkYellow,".=========."," \\_______/ ");
                Picture(a,Floor-1,C.DarkYellow," /=======\\ ","'========='");
            }
            Line(1,h,w-2,h,'_',Dim);
        }

        void Citizen(int a,int f,bool bow,bool angry,bool strings)
        {
            int b=f-(bow?3:5);
            Erase(a,b,4,f-b+1);
            if(strings)
            {
                for(int j=-1;j<=1;j+=2)
                    Line(a+j*4,2,a+j*4,b+2,'|',Gold);
                Row(a,1,"o=======o",Gold);
            }
            if(bow)
            {
                Picture(a,b,C.Gray," .---. ","( - - )",@" \___/ ",@"_/___\_");
                return;
            }
            Picture(a,b,C.Gray," .---. ",angry?@"( > < )":"( . . )",@" \___/ ");
            Row(a,b+2,angry?@" \_^_/ ":@" \=X=/ ",angry?Red:White);
            Picture(a,b+3,angry?Red:Dim,strings||angry?@"\_| |_/":@" /| |\ ",@" /___\ ",@"  | |  ");
        }

        void CityGate(double closed)
        {
            int r=Math.Min(w/3,25);
            int top=Math.Max(1,Floor-14);
            for(int d=-1;d<=1;d+=2)
            {
                int a=x+d*r;
                for(int j=top+2;j<=Floor;j++)Row(a,j,"|: :|",Dim);
                Picture(a,top,White,"|_|_|_|",@" \___/ ");
                for(int i=2;i<=R(closed*r);i++)
                {
                    int u=a-d*i, b=top+3+R(2.0*(r-i)/r);
                    if((r-i)%3==0)
                    {
                        Line(u,b,u,Floor,'|',C.DarkYellow);
                        Dot(u,b-1,'^',Gold);
                    }
                    Dot(u,b+1,'=',Gold);Dot(u,Floor-2,'=',Gold);
                }
            }
            if(closed>.98)Row(x,Floor-2,"[X]",Red);
        }

        void Temple(int scene)
        {
            Pillars();
            if(scene==0 && (t<3.8 || t>=13.2 && t<16.5))
            {
                CityGate(Ease((t<3.8?t:t-13.2)/2.8));
                return;
            }
            bool defy=scene==17 || scene==5 && t>=73 || scene==0 && t>=9.9;
            int a=scene==3?w*2/3:x;
            bool ruined=scene==12 && t>210;
            double crack=scene==12?Ease((p-.39)*1.7):scene==18?1:0;
            double fall=ruined?.88+.12*p:scene==18?Ease((p-.06)*1.35):0;
            int top=Math.Max(1,(h-(h<18?7:16))/3);
            if(scene==0 && t<6.6)top+=R((1-Ease((t-3.8)/2.8))*(h/3));
            int gaze=scene==3?R(-2+3*Ease((p-.58)*3)):R(1.5*Math.Sin(t*1.6));
            Idol(a,top,crack,fall,scene==3 && p<.33,gaze);
            if(scene==3)
            {
                Person(w/5+R(Ease(p)*w*.18),Floor,Blue,true);
                return;
            }
            if(scene==12 || scene==18)
            {
                Person(w/5,Floor,Blue,false);
                return;
            }
            int spacing=w>=80?13:10;
            int rebel=w>=65?x-spacing*2:x-spacing;
            for(int j=1;j*spacing<x-2;j++)
            {
                bool kneel=scene==5?p>.035*j:scene==0?p>.33+.02*j:false;
                if(scene==5 && p>.46 && p<.75)kneel=Math.Sin(t*3)>.1;
                bool angry=scene==17 && p>.21+.055*j;
                for(int d=-1;d<=1;d+=2)
                {
                    int u=x+d*j*spacing;
                    if(defy && u==rebel)continue;
                    Citizen(u,Floor,kneel,angry,false);
                    if(scene==5 && t>=69.7 && t<73)
                        Row(u,Floor-6,@" /\ ",Gold);
                    if(scene==17 && t>=194.65 && t<199.3)
                    {
                        int mask=Floor-4-R(6*Ease((t-194.65)/3.9));
                        Row(u,mask,"(o o)",Gold);
                    }
                }
            }
            if(h>=22 && !defy)Citizen(x,Floor,true,false,false);
            if(defy)Person(rebel,Floor,Blue,false);
        }

        void Mirror(bool angry)
        {
            Pillars();
            int a=w*2/3, f=Floor-1;
            int top=Math.Max(1,f-(h<15?7:13));
            int r=Math.Min(10,w/5);
            bool shaking=angry || p>.64;
            if(shaking)a+=R(Math.Sin(23*t));
            for(int j=top;j<=Floor;j++)
            {
                Dot(a-r,j,'|',Gold);Dot(a+r,j,'|',Gold);
            }
            Row(a,top,new string('=',2*r+1),Gold);
            Row(a,Floor,new string('=',2*r+1),Gold);
            Person(w/3,f,Blue,false);
            Person(a,f,angry?Red:Blue,false,true,angry && p>.48);
            for(int j=top;j<=Floor;j++)Dot(a+r,j,'|',Gold);
            if(shaking)for(int j=0;j<Math.Min(6,f-top);j++)
                Dot(a-r+2+j%2,top+1+j,j%2==0?'\\':'/',Red);
        }

        void Chains(bool lockIt)
        {
            Pillars();
            bool last=t>225;
            double snap=last?Ease((p-.68)*4):0;
            int r=R(Math.Min(15,w*.23)*(1-Ease(p*1.24)))+6+R(snap*w*.38);
            int f=Floor-1, z=f-(h<15?2:4);
            Person(x,f,Blue,false);
            for(int d=-1;d<=1;d+=2)
            {
                for(int i=r;i<x+2;i+=5)
                    Row(x+d*i,z+R(Math.Sin((i-r)*.13)*(1-snap)*2),"(=)=-",snap>0?Dim:White);
                Row(x+d*r,z,"[O]",Gold);
            }
            if(lockIt && p>.32 && snap<.52)
            {
                Picture(x,z-2,Gold," .---. "," |   | ","[=====]","[  o  ]","[__|__]");
                if(snap>.1)Row(x,z,"/ / /",Red);
            }
            if(lockIt && snap>=.52)
            {
                Row(x-3-R(snap*5),z+3,"[=/",Gold);
                Row(x+3+R(snap*5),z+3,"/=]",Gold);
            }
            if(snap>.2)
                for(int i=-3;i<=3;i++)Dot(x+i*3,z-R(Math.Sin(i*3)*snap*4),'*',Blue);
        }

        void Scales(bool revolt)
        {
            Sky();
            int r=Math.Min(w/3,24), center=Math.Max(3,y-3);
            int slope=R(Math.Min(3,h/6)*(revolt?1-2*Ease(p*1.8):Ease((p-.23)*1.6))+.55*Math.Sin(t*2.4)*(1-p));
            int drop=revolt?R(Ease((p-.56)*2.5)*h*.23):0;
            for(int j=center;j<Floor;j++)Row(x,j,"|:|",C.DarkYellow);
            Row(x,Floor,"/========\\",Gold);
            for(int d=-1;d<=1;d+=2)
            {
                int a=x+d*r,b=center-d*slope+drop,pan=Math.Min(h,b+Math.Max(4,h/3));
                Line(x,center,a,b,'=',Gold);
                for(int j=1;j<pan-b;j++)
                {
                    int off=6*j/(pan-b);
                    Dot(a-off,b+j,'/',Dim);Dot(a+off,b+j,'\\',Dim);
                }
                Row(a,pan,@"\___________/",White);
                if(d<0)Picture(a,pan-2,Gold,@"\_/\_/\_/",@"[=======]");
                else Picture(a,pan-3,Blue,@"  \ | /  ",@"(=)   (=)",@"  / | \  ");
            }
            Row(x,center,drop>0?"\\ /":"(O)",drop>0?Red:White);
        }

        void Fork(bool trapped)
        {
            Sky();
            int r=R(w*.29*(trapped?1-Ease(p)*.84:1));
            int f=Floor, split=h/2;
            for(int d=-1;d<=1;d+=2)
            {
                Pine(x+d*(r+5),f,h*3/4,Deep);
                for(int j=0;j<split;j++)
                {
                    int a=x+d*(r-(r*j/split));
                    Row(a,j+2,d<0?@"\     \":"/     /",Dim);
                }
                int post=x+d*Math.Max(6,r-2);
                if(!trapped || p<.31)
                {
                    Row(post,3,d<0?"<==[X]":"[ ]==>",d<0?Gold:Blue);
                    Line(post,4,post,split,'|',C.DarkYellow);
                }
            }
            int step=trapped?0:R(Math.Sin(p*Turn)*Math.Min(10,w/7));
            Person(x+step,f,Blue,!trapped,step<0);
        }

        void Crowd(int scene)
        {
            int count=Math.Max(1,(x-6)/14);
            if(scene==1 || scene==8)
            {
                if(h>=18)
                {
                    int a=x+R(Math.Sin(t*2)*2);
                    Picture(x,1,Gold,@"         /\         ",@"   _/\__/  \__/\_   ",@"   \____________/   ");
                    Row(x,4,"<             >",White);
                    Row(a,4,"(@)",Red);Row(x,5,"'-----------'",Gold);
                }
            }
            bool puppet=scene==9;
            for(int i=-count;i<=count;i++)
            {
                if(i==0)continue;
                int a=x+i*(x-6)/count;
                int f=Floor-(puppet?R(Math.Min(2,(h-8)/2)*(1+Math.Cos(4*t+i))):0);
                Citizen(a,f,false,scene==8,puppet);
                if(scene==8)
                    Row(a-Math.Sign(i)*R(1.5+1.5*Math.Sin(t*4)),f-7,i<0?"---->":"<----",Red);
                if(scene==1 && p>.48) Row(a,f-4,i<0?"(  .. )":"( ..  )",White);
                if(scene==11)
                {
                    int z=f-4-R(4*(1-Ease((p-.3)*1.7)));
                    Picture(a,z-1,Gold,".-----.","| o o |",@" \___/ ");
                }
            }
            if(scene==1 || scene==8)
            {
                int lift=scene==8?R(Ease((p-.48)*3)*Math.Min(3,h/7)):0;
                Person(x,Floor-lift,Blue,false);
            }
            else if(scene==9)
            {
                Citizen(x,Floor-R(Math.Min(2,(h-8)/2)*(1+Math.Cos(4*t))),false,false,true);
            }
            else Person(x,Floor,Blue,false);
        }

        void Town()
        {
            int n=w/20;
            for(int i=0;i<n;i++)
            {
                int a=(2*i+1)*w/(2*n), top=Math.Max(1,y-6);
                Picture(a,top,Dim,@"      /\      ",@"     /  \     ",@"    /    \    ",@"   /______\   ");
                Picture(a,top+4,Gold,"+---------+","|    |    |","|    |    |","|    |    |","+---------+");
                int closed=R(5*Ease(p*2-i/(double)n));
                for(int j=1;j<=3;j++)
                    for(int d=0;d<closed;d++)
                    {
                        Dot(a-4+d,top+4+j,'#',C.DarkRed);
                        Dot(a+4-d,top+4+j,'#',C.DarkRed);
                    }
            }
            Person(R(w*(.17+.66*Ease(p))),Floor,Blue,true);
        }

        void Leave()
        {
            Sky();
            int a=x, r=Math.Min(10,w/7), top=Math.Max(1,Floor-15);
            double open=Ease(p*5)*(1-Ease((p-.57)*5));
            int panel=R(r*(1-open));
            for(int j=top;j<=Floor;j++)
            {
                for(int d=-1;d<=1;d+=2)
                {
                    Dot(a+d*r,j,'|',Gold);
                    if(panel>0)Dot(a+d*(r-panel),j,'|',C.DarkYellow);
                    if(j==y)Dot(a+d*(r-panel+1),j,'o',Gold);
                }
            }
            Row(a,top,new string('=',r*2+1),Gold);
            Line(1,h,w-2,h,'_',Dim);
            if(open>.5)Row(a,top+1,"\\ | /",White);
            int length=R(8*open);
            for(int j=1;j<=length;j++)
            {
                Dot(a+r+j,Floor-j/2,'-',Gold);
                Dot(a-r-j,Floor-j/2,'-',Gold);
            }
            int u=R(w*(.16+.69*Ease(p)));
            Person(u,Floor,Blue,p>.02 && p<.96);
        }

        internal void Draw(int scene)
        {
            switch(scene)
            {
                case 0:case 3:case 5:case 12:case 17:case 18:Temple(scene);break;
                case 1:case 8:case 9:case 11:Crowd(scene);break;
                case 2:case 14:Mirror(scene==14);break;
                case 4:case 13:Chains(scene==13);break;
                case 6:case 16:Scales(scene==16);break;
                case 7:case 15:Fork(scene==15);break;
                case 10:Town();break;
                case 19:Leave();break;
            }
        }
    }
}