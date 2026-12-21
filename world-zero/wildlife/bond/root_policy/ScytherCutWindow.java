package origins.partybond.root;
/** Pure scope-local, contiguous observed ticks. Only native owner-confirmed successful casts call gain. */
final class ScytherCutWindow{
    enum Side{LEFT,RIGHT}
    private Side previous;private int previousTick=-1,edgeUntil,count,last=-1;
    void clear(){previous=null;previousTick=-1;edgeUntil=0;count=0;last=-1;}
    boolean advance(int t){if(t<0||t>Integer.MAX_VALUE-160){clear();return false;}if(last>=0&&(t<last||t>last+1))clear();last=t;
        if(previous!=null&&t>=previousTick+80)previous=null;if(count>0&&t>=edgeUntil){count=0;edgeUntil=0;}return true;}
    boolean opposite(Side s,int t){return advance(t)&&s!=null&&previous!=null&&previous!=s;}
    int gain(Side s,int t){if(s==null||!advance(t))return -1;boolean alternate=previous!=null&&previous!=s;previous=s;previousTick=t;
        if(alternate&&count<2){if(count==0)edgeUntil=t+160;count++;}return count;}
    int count(int t){return advance(t)?count:0;}
    int consume(int t){int n=count(t);count=0;edgeUntil=0;return n;}
}
