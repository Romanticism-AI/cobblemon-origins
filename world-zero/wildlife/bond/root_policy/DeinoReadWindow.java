package origins.partybond.root;
import origins.partybond.root.SolosisPressureBook.Key;
/** OFF single current personal target read; never interchangeable by body or Pokemon UUID. */
final class DeinoReadWindow {
    private Key target;private int expires;
    void clear(){target=null;expires=0;}
    void advance(int t){if(t>=expires)clear();}
    boolean alias(Key k){return k==null||!k.valid()||target!=null&&(target.entity().equals(k.entity())||target.pokemon().equals(k.pokemon()))&&!target.same(k);}
    boolean exact(Key k,int t){advance(t);return target!=null&&target.same(k);}
    boolean arm(Key k,int t){if(alias(k)||t<0||t>Integer.MAX_VALUE-100)return false;target=k;expires=t+100;return true;}
    boolean consume(Key k,int t){if(!exact(k,t))return false;clear();return true;}
}
