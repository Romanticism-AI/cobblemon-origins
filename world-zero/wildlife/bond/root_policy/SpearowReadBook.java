package origins.partybond.root;
import java.util.*;
import java.util.function.Predicate;
import origins.partybond.root.SolosisPressureBook.Key;
/** OFF one exact Read, own first-hit history, one next-shot Talon window. */
final class SpearowReadBook{
    private record First(Key k,UUID cast,int tick){}
    private record Armed(Key k,int expires){}
    private final Map<UUID,First> first=new HashMap<>();
    private Armed armed;private int talonUntil;
    void clear(){first.clear();armed=null;talonUntil=0;}
    void purge(int t,Predicate<Key> invalid){first.values().removeIf(f->t-f.tick>120||invalid.test(f.k));if(armed!=null&&(t>=armed.expires||invalid.test(armed.k)))armed=null;if(t>=talonUntil)talonUntil=0;}
    boolean marked(Key k,int t){return armed!=null&&t<armed.expires&&armed.k.same(k);}
    boolean hasRead(int t){return armed!=null&&t<armed.expires;}
    boolean alias(Key k){if(k==null||!k.valid())return true;if(armed!=null&&(armed.k.entity().equals(k.entity())||armed.k.pokemon().equals(k.pokemon()))&&!armed.k.same(k))return true;
        for(var f:first.values())if((f.k.entity().equals(k.entity())||f.k.pokemon().equals(k.pokemon()))&&!f.k.same(k))return true;return false;}
    boolean consume(Key k,int t){if(!marked(k,t))return false;armed=null;return true;}
    boolean talon(int t){return t<talonUntil;}
    boolean armTalon(int t){if(t<0||t>Integer.MAX_VALUE-60||talon(t))return false;talonUntil=t+60;return true;}
    boolean launch(boolean shot,int t){if(!shot||!talon(t))return false;talonUntil=0;return true;}
    /** Known actual direct hit. Returns null on alias/replay/cap, otherwise whether it can arm exactly once. */
    Boolean observe(Key k,UUID cast,int t,boolean fast,boolean icdReady){if(alias(k)||cast==null||cast.equals(new UUID(0,0)))return null;if(!icdReady||hasRead(t))return false;
        var old=first.get(k.entity());if(old!=null&&old.cast.equals(cast))return null;if(fast||old!=null&&old.k.same(k)&&t-old.tick<=120)return true;
        if(old==null&&first.size()>=128)return null;first.put(k.entity(),new First(k,cast,t));return false;}
    boolean arm(Key k,int t){if(alias(k)||hasRead(t)||t<0||t>Integer.MAX_VALUE-100)return false;armed=new Armed(k,t+100);first.clear();return true;}
}
