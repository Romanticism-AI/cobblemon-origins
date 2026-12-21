package origins.partybond.root;
import java.util.*;
import java.util.function.Predicate;
/** Private per-owner exact two-mark ledger. All-or-none consumption precedes native damage. */
final class SolosisPressureBook{
    record Key(UUID entity,UUID pokemon,Object body){boolean valid(){return entity!=null&&pokemon!=null&&!entity.equals(new UUID(0,0))&&!pokemon.equals(new UUID(0,0))&&body!=null;}boolean same(Key k){return k!=null&&valid()&&k.valid()&&entity.equals(k.entity)&&pokemon.equals(k.pokemon)&&body==k.body;}}
    record Mark(Key key,int count,int expires){}
    private final Map<UUID,Mark> rows=new HashMap<>();
    Mark read(Key k){if(k==null||!k.valid())return null;var m=rows.get(k.entity);return m!=null&&m.key.same(k)?m:null;}
    boolean alias(Key k){if(k==null||!k.valid())return true;if(rows.containsKey(k.entity)&&read(k)==null)return true;for(var m:rows.values())if(m.key.pokemon.equals(k.pokemon)&&!m.key.same(k))return true;return false;}
    boolean canGrantAll(List<Key> keys){if(keys==null)return false;var entities=new HashSet<UUID>();var pokemon=new HashSet<UUID>();int fresh=0;for(var k:keys){if(alias(k)||!entities.add(k.entity)||!pokemon.add(k.pokemon))return false;if(read(k)==null)fresh++;}return fresh+rows.size()<=256;}
    boolean grant(Key k,int t){if(alias(k)||t<0||t>Integer.MAX_VALUE-140)return false;var m=read(k);if(m==null&&rows.size()>=256)return false;rows.put(k.entity,new Mark(k,Math.min(2,m==null||t>=m.expires?1:m.count+1),t+140));return true;}
    boolean decrement(Mark m,int t){if(m==null||m.count!=2||t>=m.expires||rows.get(m.key.entity)!=m)return false;rows.put(m.key.entity,new Mark(m.key,1,m.expires));return true;}
    boolean remove(Key k){var m=read(k);return m!=null&&rows.remove(k.entity,m);}
    int consume(List<Mark> exact,int t){if(exact==null||t<0)return -1;var unique=new HashSet<UUID>();int total=0;for(var m:exact){if(m==null||t>=m.expires||rows.get(m.key.entity)!=m||!unique.add(m.key.entity))return -1;total+=m.count;}
        for(var m:exact)rows.remove(m.key.entity);return total;}
    void purge(int t,Predicate<Mark> remove){rows.values().removeIf(m->t>=m.expires||remove.test(m));}
    int size(){return rows.size();}
    void clear(){rows.clear();}
}
