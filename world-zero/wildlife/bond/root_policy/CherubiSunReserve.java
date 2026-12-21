package origins.partybond.root;
/** OFF exact encounter clock; daylight is sampled only at start of each complete reserve interval. */
final class CherubiSunReserve{
    private Object encounter;private int anchor=-1,last=-1,lastFight=-1,required,count;
    void clear(){encounter=null;anchor=-1;last=-1;lastFight=-1;required=0;count=0;}
    int advance(int t,Object fight,boolean daylight){
        if(t<0||t>Integer.MAX_VALUE-160){clear();return 0;}
        if(last>=0&&(t<last||t>last+1)){encounter=null;anchor=-1;}
        if(lastFight>=0&&t-lastFight>=160)count=0;
        if(t==last)return count;
        if(fight==null){anchor=-1;encounter=null;}
        else{if(anchor<0||encounter!=fight){anchor=t;encounter=fight;required=daylight?80:120;}
            else if(t-anchor>=required){count=Math.min(2,count+1);anchor=t;required=daylight?80:120;}lastFight=t;}
        last=t;return count;
    }
    int count(){return count;}
    boolean consume(int expected){if(expected!=count||count<1)return false;count--;return true;}
}
