package origins.partybond.root;
import java.io.IOException;
import java.util.UUID;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.NativeChikoritaSootheWind.*;
/** OFF F038 saved-world clock cooldown begins with accepted aim (7+200 ticks), never resets on specimen/rebind. */
final class NativeSootheWindCooldownCustody{
    private final MinecraftServer server;private final class_3218 world;private final class_3222 priest;private final SootheWindCooldownLedger ledger;
    private NativeSootheWindCooldownCustody(MinecraftServer s,class_3218 w,class_3222 p,SootheWindCooldownLedger l){server=s;world=w;priest=p;ledger=l;}
    static NativeSootheWindCooldownCustody candidateOnly(boolean enabled,MinecraftServer s,class_3218 w,class_3222 p,SootheWindCooldownLedger l,UUID worldId)throws IOException{
        if(!enabled)return new NativeSootheWindCooldownCustody(null,null,null,null);
        if(s==null||w==null||p==null||l==null||!l.boundWorld(worldId)||!s.method_18854()||w.method_8503()!=s||p.method_37908()!=w)
            throw new IOException("missing independent F038 saved-world ledger");
        return new NativeSootheWindCooldownCustody(s,w,p,l);
    }
    private boolean live(int t){return server!=null&&server.method_18854()&&server.method_3780()==t&&priest.method_37908()==world&&priest.method_5805()
        &&!priest.method_31481()&&priest.field_13987!=null&&priest.field_13987.method_32311()==priest&&server.method_3760().method_14602(priest.method_5667())==priest;}
    boolean ready(Scope s,int t){if(!live(t)||s==null||!s.valid())return false;try{return ledger.ready(priest.method_5667(),world.method_8510());}catch(IOException|RuntimeException denied){return false;}}
    Cooldown reserve(Scope s,Object cue,int t,int until){
        if(!live(t)||s==null||!s.valid()||cue==null||t<0||t>Integer.MAX_VALUE-DURABLE_FROM_AIM||until!=t+DURABLE_FROM_AIM)return null;
        try{long saved=world.method_8510();var r=ledger.reserve(priest.method_5667(),s.chikorita(),saved);
            if(r==null||!live(t)||world.method_8510()!=saved||!ledger.retains(r,saved))return null;
            return new Cooldown(r,cue,priest.method_5667(),t,until);
        }catch(IOException|RuntimeException denied){return null;}
    }
    boolean retains(Cooldown c,int t){
        if(!live(t)||c==null||!(c.independentLedger() instanceof SootheWindCooldownLedger.Reservation r)||c.owner()==null||!c.owner().equals(priest.method_5667())
            ||!r.owner().equals(c.owner())||!c.valid(c.cue(),c.owner(),c.aimTick())||t<c.aimTick()||t>=c.until())return false;
        try{return ledger.retains(r,world.method_8510());}catch(IOException|RuntimeException denied){return false;}
    }
}
