package origins.partybond.root;
import java.io.IOException;
import java.util.UUID;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.NativeCaterpieThreadLine.*;
import static origins.partybond.root.CaterpieThreadLine.*;

/** OFF saved-world owner/root/skill cooldown custody; JVM tick is only callback identity. */
final class NativeCaterpieCooldownCustody{
    private final MinecraftServer server;private final class_3218 world;private final class_3222 hunter;private final CaterpieCooldownLedger ledger;
    private NativeCaterpieCooldownCustody(MinecraftServer s,class_3218 w,class_3222 h,CaterpieCooldownLedger l){server=s;world=w;hunter=h;ledger=l;}
    static NativeCaterpieCooldownCustody candidateOnly(boolean enabled,MinecraftServer s,class_3218 w,class_3222 h,CaterpieCooldownLedger l,UUID admittedSavedWorld)throws IOException{
        if(!enabled)return new NativeCaterpieCooldownCustody(null,null,null,null);
        if(s==null||w==null||h==null||l==null||!l.boundWorld(admittedSavedWorld)||!s.method_18854()||w.method_8503()!=s||h.method_37908()!=w)
            throw new IOException("missing independently bound F037 saved-world ledger");
        return new NativeCaterpieCooldownCustody(s,w,h,l);
    }
    private boolean live(int t){return server!=null&&server.method_18854()&&server.method_3780()==t&&hunter.method_37908()==world&&hunter.method_5805()
        &&!hunter.method_31481()&&hunter.field_13987!=null&&hunter.field_13987.method_32311()==hunter&&server.method_3760().method_14602(hunter.method_5667())==hunter;}
    boolean ready(Scope s,Skill skill,int t){
        if(!live(t)||s==null||!s.valid()||skill==null)return false;
        try{return ledger.ready(hunter.method_5667(),skill,world.method_8510());}catch(IOException|RuntimeException failed){return false;}
    }
    Cooldown reserve(Scope s,Shot shot,Skill skill,int t,int until){
        if(!live(t)||s==null||!s.valid()||shot==null||shot.operation()==null||skill==null||t<0||t>Integer.MAX_VALUE-skill.cd||until!=t+skill.cd)return null;
        try{long saved=world.method_8510();var r=ledger.reserve(hunter.method_5667(),s.caterpie(),skill,saved);
            if(r==null||!live(t)||world.method_8510()!=saved||!ledger.retains(r,saved))return null;
            return new Cooldown(r,shot.operation(),hunter.method_5667(),skill,t,until);
        }catch(IOException|RuntimeException denied){return null;}
    }
    boolean retains(Cooldown receipt,int t){
        if(!live(t)||receipt==null||!(receipt.independentLedger() instanceof CaterpieCooldownLedger.Reservation r)||receipt.owner()==null
            ||!receipt.owner().equals(hunter.method_5667())||!r.owner().equals(receipt.owner())||r.skill()!=receipt.skill()
            ||receipt.skill()==null||!receipt.valid(receipt.operation(),receipt.owner(),receipt.skill(),receipt.liveTick())||t<receipt.liveTick()||t>=receipt.until())return false;
        try{return ledger.retains(r,world.method_8510());}catch(IOException|RuntimeException denied){return false;}
    }
}
