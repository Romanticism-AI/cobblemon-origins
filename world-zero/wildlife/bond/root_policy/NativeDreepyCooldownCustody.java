package origins.partybond.root;
import java.io.IOException;
import java.util.UUID;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.NativeDreepyDriftline.*;
/** OFF F040 exact saved-world root/lane custody, not JVM tick or particular Dreepy specimen. */
final class NativeDreepyCooldownCustody{
    private final MinecraftServer server;private final class_3218 world;private final class_3222 hunter;private final DreepyCooldownLedger ledger;
    private NativeDreepyCooldownCustody(MinecraftServer s,class_3218 w,class_3222 h,DreepyCooldownLedger l){server=s;world=w;hunter=h;ledger=l;}
    static NativeDreepyCooldownCustody candidateOnly(boolean on,MinecraftServer s,class_3218 w,class_3222 h,DreepyCooldownLedger l,UUID worldId)throws IOException{
        if(!on)return new NativeDreepyCooldownCustody(null,null,null,null);
        if(s==null||w==null||h==null||l==null||!l.boundWorld(worldId)||!s.method_18854()||w.method_8503()!=s||h.method_37908()!=w)
            throw new IOException("missing independent F040 world ledger");
        return new NativeDreepyCooldownCustody(s,w,h,l);}
    private boolean live(int t){return server!=null&&server.method_18854()&&server.method_3780()==t&&hunter.method_37908()==world&&hunter.method_5805()
        &&!hunter.method_31481()&&hunter.field_13987!=null&&hunter.field_13987.method_32311()==hunter&&server.method_3760().method_14602(hunter.method_5667())==hunter;}
    static DreepyCooldownLedger.Lane lane(Technique k){return k==Technique.DRIFTLINE?DreepyCooldownLedger.Lane.DRIFTLINE:DreepyCooldownLedger.Lane.RETURN_LANE;}
    boolean ready(Scope s,Technique k,int t){
        if(!live(t)||s==null||!s.valid()||k==null)return false;
        try{return ledger.ready(hunter.method_5667(),lane(k),world.method_8510());}catch(IOException|RuntimeException ex){return false;}}
    Cooldown reserve(Scope s,Action a,int t,int until){
        if(!live(t)||s==null||!s.valid()||a==null||a.cue()==null||a.technique()==null||t<0||t>Integer.MAX_VALUE-a.technique().cd||until!=t+a.technique().cd)return null;
        try{long now=world.method_8510();var r=ledger.reserve(hunter.method_5667(),s.dreepy(),lane(a.technique()),now);
            if(r==null||!live(t)||world.method_8510()!=now||!ledger.retains(r,now))return null;
            return new Cooldown(r,a.cue(),hunter.method_5667(),a.technique(),t,until);
        }catch(IOException|RuntimeException ex){return null;}}
    boolean retained(Cooldown c,int t){
        if(!live(t)||c==null||!(c.ledger() instanceof DreepyCooldownLedger.Reservation r)||c.owner()==null||!c.owner().equals(hunter.method_5667())
            ||!r.owner().equals(c.owner())||c.technique()==null||r.lane()!=lane(c.technique())||t<c.tick()||t>=c.until())return false;
        try{return ledger.retains(r,world.method_8510());}catch(IOException|RuntimeException ex){return false;}}
}
