package origins.partybond.root;
import java.util.Arrays;
/** OFF strict per-charge expiry, no cap-refresh or duplicate budget. */
final class NativeChargeWindow {
    private final int[] expiry;private final int life;private long revision;
    NativeChargeWindow(int max,int life){if(max<1||max>3||life<1||life>360)throw new IllegalArgumentException();expiry=new int[max];this.life=life;}
    void advance(int t){for(int i=0;i<expiry.length;i++)if(expiry[i]>0&&t>=expiry[i]){expiry[i]=0;revision++;}}
    int count(int t){advance(t);int n=0;for(int x:expiry)if(x>0)n++;return n;}
    boolean gain(int t){if(t<0||t>Integer.MAX_VALUE-life)return false;advance(t);for(int i=0;i<expiry.length;i++)if(expiry[i]==0){expiry[i]=t+life;revision++;return true;}return false;}
    long revision(){return revision;}
    boolean consume(int n,long rev,int t){if(n!=count(t)||revision!=rev)return false;clear();return true;}
    void clear(){if(Arrays.stream(expiry).anyMatch(x->x>0))revision++;Arrays.fill(expiry,0);}
}
