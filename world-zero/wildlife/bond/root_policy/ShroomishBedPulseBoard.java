package origins.partybond.root;
import java.util.*;
/** OFF pure cross-provider active-potency selection; no native heal. Candidate policy must be separately approved. */
final class ShroomishBedPulseBoard{
    record Offer(UUID bed,UUID owner,UUID recipient,Object body,Object connection,Object life,int milli,int nextDue,boolean due){}
    private final HashMap<UUID,Integer> last=new HashMap<>();private final IdentityHashMap<Offer,Boolean> selected=new IdentityHashMap<>();private int selectionTick=-1;
    private static boolean real(UUID x){return x!=null&&!x.equals(new UUID(0,0));}
    List<Offer> select(List<Offer> offers,int t){
        selected.clear();selectionTick=-1;
        if(offers==null||offers.size()>16384||t<0||t>Integer.MAX_VALUE-40)return null;
        var groups=new TreeMap<UUID,List<Offer>>();var uniq=new HashSet<List<UUID>>();
        for(var o:offers){if(o==null||!real(o.bed)||!real(o.owner)||!real(o.recipient)||o.body==null||o.connection==null||o.life==null||o.milli<=0||o.milli>180000||o.nextDue<t||o.nextDue>t+40||o.due!=(o.nextDue==t)||!uniq.add(List.of(o.bed,o.recipient)))return null;
            groups.computeIfAbsent(o.recipient,k->new ArrayList<>()).add(o);}
        var out=new ArrayList<Offer>();
        for(var g:groups.values()){var a=g.getFirst();for(var o:g)if(o.body!=a.body||o.connection!=a.connection||o.life!=a.life)return null;
            if(last.containsKey(a.recipient)&&t<last.get(a.recipient)+40)continue;
            int strongest=g.stream().filter(o->o.nextDue<t+40).mapToInt(Offer::milli).max().orElse(0);
            // A stronger still-active bed with asynchronous next pulse suppresses the weaker current one.
            // This deliberately avoids duplicate healing, and does not reschedule any original pulse.
            g.stream().filter(o->o.due&&o.milli==strongest).min(Comparator.comparing(Offer::owner).thenComparing(Offer::bed)).ifPresent(out::add);
        }
        long fresh=out.stream().filter(o->!last.containsKey(o.recipient)).count();if(fresh+last.size()>65536)return null;for(var o:out)selected.put(o,Boolean.TRUE);selectionTick=t;return List.copyOf(out);
    }
    boolean paid(Offer o,int t){if(o==null||t!=selectionTick||!selected.containsKey(o)||!o.due||o.nextDue!=t||!real(o.recipient)||last.containsKey(o.recipient)&&t<last.get(o.recipient)+40||last.size()>=65536&&!last.containsKey(o.recipient))return false;selected.remove(o);last.put(o.recipient,t);return true;}
}
