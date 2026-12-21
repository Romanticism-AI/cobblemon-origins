package origins.partybond.root;
/** OFF one owner current-combat Heat resource. One positive actual cast at most, no periodic hits. */
final class CharmanderHeatWindow{
    private int count,lastFire=-1,last=-1;
    void clear(){count=0;lastFire=-1;last=-1;}
    int advance(int t){if(t<0||t>Integer.MAX_VALUE-160){clear();return 0;}if(last>=0&&(t<last||t>last+1))clear();last=t;if(lastFire>=0&&t-lastFire>=160){count=0;lastFire=-1;}return count;}
    int gain(int t){advance(t);lastFire=t;count=Math.min(3,count+1);return count;}
    int vent(int t){int c=advance(t);count=0;lastFire=-1;return c;}
    int tailflare(int t){return advance(t)==3?vent(t):0;}
}
