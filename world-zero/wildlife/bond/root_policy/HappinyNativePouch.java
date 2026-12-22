package origins.partybond.root;

/** A reserved heal is an ephemeral one-use effect; the independent saved-world ledger fences the 280t ICD. */
final class HappinyNativePouch{
    private int last=-1,observed=-1;private boolean charge,eligible;
    boolean charged(){return charge;}
    void clear(){last=-1;observed=-1;charge=false;eligible=false;}
    void advance(int t){
        if(t<0||observed>=0&&(t<observed||t>observed+1)){clear();}
        observed=t;if(last>=0&&t-last>=160)last=-1;eligible=false;
    }
    /** Native heal receipt already independently verified. One event per exact tick is admitted by this Patch Up lane. */
    boolean effective(int t){
        if(t<0||t!=observed||charge||last==t)return false;
        eligible=last>=0&&t-last>0&&t-last<160;
        last=t;return eligible;
    }
    boolean charge(int t){
        if(charge||!eligible||t!=observed||t!=last)return false;
        charge=true;eligible=false;last=-1;return true;
    }
    boolean consume(){if(!charge)return false;charge=false;last=-1;return true;}
    static boolean spend(boolean charged,boolean ally,float hp,float max){return charged&&ally&&Float.isFinite(hp)&&Float.isFinite(max)&&hp>0&&max>0&&(double)hp<.4d*max;}
}
