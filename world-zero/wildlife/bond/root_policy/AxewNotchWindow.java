package origins.partybond.root;
/** OFF per-owner complete cast pair window, each Notch own 200t lifetime. */
final class AxewNotchWindow{
    enum Kind{CLAW,FURROW}
    private Kind previous;private int prevTick=-1,count,last=-1;private final int[] expiry=new int[2];
    void clear(){previous=null;prevTick=-1;count=0;last=-1;expiry[0]=expiry[1]=0;}
    boolean advance(int t){if(t<0||t>Integer.MAX_VALUE-200){clear();return false;}if(last>=0&&(t<last||t>last+1))clear();last=t;
        while(count>0&&t>=expiry[0]){expiry[0]=expiry[1];expiry[1]=0;count--;}if(previous!=null&&t-prevTick>160)previous=null;return true;}
    int impact(Kind k,int t){if(k==null||!advance(t))return -1;if(previous!=null&&previous!=k){previous=null;if(count<2)expiry[count++]=t+200;}else{previous=k;prevTick=t;}return count;}
    int count(int t){return advance(t)?count:0;}
    int consume(int t){int c=count(t);count=0;expiry[0]=expiry[1]=0;return c;}
}
