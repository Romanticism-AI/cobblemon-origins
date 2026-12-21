package origins.wilddrops;
import java.lang.reflect.Method;
import java.nio.file.Path;
import java.util.*;
import net.fabricmc.fabric.api.attachment.v1.AttachmentTarget;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import net.minecraft.class_1799;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_3324;

/** Actual typed write sequence, never registered; active runtime absent. */
final class FiftyDropGrantWriter {
    private static final String ACTIVE_RUNTIME=null;
    interface Host extends FiftyDropGrantReceipt.Frozen{
        boolean exactFrozenStarted(class_3218 w,class_3222 p,FiftyDropGrantReceipt.Mark m,String activeRuntime);
        boolean priorSettled(class_3218 w,class_3222 p,FiftyDropGrantReceipt.Mark previous,FiftyDropGrantReceipt.Mark next);
        Path playerdata(class_3218 w);
        void quarantine(class_3218 w,class_3222 p,FiftyDropGrantReceipt.Mark m);
    }
    private final Host host;private final AttachmentType<FiftyDropGrantReceipt.Mark> type;private final Method save;private final FiftyDropCapacityRead.Index index;
    private FiftyDropGrantWriter(Host h,AttachmentType<FiftyDropGrantReceipt.Mark> t,Method s,FiftyDropCapacityRead.Index i){host=h;type=t;save=s;index=i;}
    static FiftyDropGrantWriter candidateOnly(boolean enabled,Host h,AttachmentType<FiftyDropGrantReceipt.Mark> t,byte[] index)throws Exception{
        if(!enabled)return new FiftyDropGrantWriter(null,null,null,null);if(ACTIVE_RUNTIME==null)throw new IllegalStateException("no separately reviewed active stage33 runtime");if(h==null||!FiftyDropGrantReceipt.descriptor(t))throw new IllegalArgumentException("independent frozen grant host required");var s=class_3324.class.getDeclaredMethod("method_14577",class_3222.class);if(s.getReturnType()!=Void.TYPE||!s.trySetAccessible())throw new IllegalStateException("native save ABI drift");return new FiftyDropGrantWriter(h,t,s,new FiftyDropCapacityRead.Index(index));
    }
    private static class_1799[] snapshot(class_3222 p){var inv=p.method_31548();var out=new class_1799[41];for(int i=0;i<41;i++)out[i]=inv.method_5438(i).method_7972();return out;}
    FiftyDropGrantReceipt.Ticket begin(class_3218 w,class_3222 player,FiftyDropGrantReceipt.Mark mark)throws Exception{
        if(host==null||w==null||player==null||!FiftyDropGrantReceipt.valid(mark)||!mark.owner().equals(player.method_5667()))return null;
        var s=w.method_8503();if(!s.method_18854()||!s.method_3828()||!s.method_43500()||s.method_3724()||player.method_37908()!=w||s.method_3760().method_14602(player.method_5667())!=player||!player.method_5805()||!host.exactFrozenStarted(w,player,mark,ACTIVE_RUNTIME))return null;
        var actor=(AttachmentTarget)player;var previous=actor.getAttached(type);if(!host.priorSettled(w,player,previous,mark))return null;
        if(player.method_31548().field_7545!=mark.selected())return null;var before=snapshot(player);var after=FiftyDropGrantReceipt.project(mark,before,index,w.method_30349());Path directory=host.playerdata(w);
        if(after==null||directory==null||!host.exactFrozenStarted(w,player,mark,ACTIVE_RUNTIME))return null;
        var ticket=new FiftyDropGrantReceipt.Ticket(mark,before,directory,w.method_30349(),Thread.currentThread());if(!host.stillFrozen(ticket)||!FiftyDropGrantReceipt.same(before,snapshot(player)))return null;
        try{var inv=player.method_31548();for(var place:mark.placements())inv.method_5447(place.slot(),after[place.slot()]);inv.method_5431();
            if(inv.field_7545!=mark.selected()||!FiftyDropGrantReceipt.same(after,snapshot(player))||!host.stillFrozen(ticket))throw new IllegalStateException("uncertain inventory change");
            actor.setAttached(type,mark);if(!mark.equals(actor.getAttached(type))||!host.stillFrozen(ticket))throw new IllegalStateException("uncertain same-file marker");save.invoke(s.method_3760(),player);return ticket;
        }catch(Exception|LinkageError failure){host.quarantine(w,player,mark);throw failure;}
    }
    FiftyDropGrantReceipt.Durable verify(FiftyDropGrantReceipt.Ticket t)throws Exception{return host==null?null:FiftyDropGrantReceipt.readback(t,type,index,host);}
}
