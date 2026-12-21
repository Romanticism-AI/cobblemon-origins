package origins.partybond.root;

import java.io.IOException;
import java.util.UUID;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.NativeTogepiWish.*;

/** OFF bridge: durable saved-world clock for persistent F029 cooldown, live native tick only for immutable cast receipt. */
final class NativeWishCooldownCustody {
    private final MinecraftServer server;private final class_3218 world;private final class_3222 priest;private final WishCooldownLedger ledger;
    private NativeWishCooldownCustody(MinecraftServer s,class_3218 w,class_3222 p,WishCooldownLedger l){server=s;world=w;priest=p;ledger=l;}
    static NativeWishCooldownCustody candidateOnly(boolean enabled,MinecraftServer s,class_3218 w,class_3222 p,WishCooldownLedger ledger,UUID admittedSavedWorld)throws IOException{
        if(!enabled)return new NativeWishCooldownCustody(null,null,null,null);
        if(s==null||w==null||p==null||ledger==null||!ledger.boundWorld(admittedSavedWorld)||!s.method_18854()||w.method_8503()!=s||p.method_37908()!=w)
            throw new IOException("missing independently bound F029 saved-world ledger");
        return new NativeWishCooldownCustody(s,w,p,ledger);
    }
    private boolean live(int tick){return server!=null&&server.method_18854()&&server.method_3780()==tick&&priest.method_37908()==world
        &&priest.method_5805()&&!priest.method_31481()&&priest.field_13987!=null&&priest.field_13987.method_32311()==priest
        &&server.method_3760().method_14602(priest.method_5667())==priest;}
    boolean ready(Scope scope,int liveTick){
        if(!live(liveTick)||scope==null||!scope.valid())return false;
        try{return ledger.ready(priest.method_5667(),world.method_8510());}catch(IOException|RuntimeException failed){return false;}
    }
    Cooldown reserve(Scope scope,Object cue,int tick,int until){
        if(!live(tick)||scope==null||!scope.valid()||cue==null||tick<0||tick>Integer.MAX_VALUE-TogepiWish.COOLDOWN
            ||until!=tick+TogepiWish.COOLDOWN)return null;
        try{
            long saved=world.method_8510();
            var record=ledger.reserve(priest.method_5667(),scope.togepi(),saved);
            if(record==null||!live(tick)||world.method_8510()!=saved||!ledger.retains(record,saved))return null;
            return new Cooldown(record,cue,priest.method_5667(),scope.togepi(),tick,until);
        }catch(IOException|RuntimeException failed){return null;}
    }
    boolean retains(Cooldown receipt,int liveTick){
        if(!live(liveTick)||receipt==null||!(receipt.independentLedger() instanceof WishCooldownLedger.Reservation row)
            ||receipt.owner()==null||!receipt.owner().equals(priest.method_5667())||!row.owner().equals(receipt.owner())||!row.specimen().equals(receipt.togepi())
            ||!receipt.valid(receipt.cue(),receipt.owner(),receipt.togepi(),receipt.accepted())||liveTick<receipt.accepted()||liveTick>=receipt.until())return false;
        try{return ledger.retains(row,world.method_8510());}catch(IOException|RuntimeException failed){return false;}
    }
}
