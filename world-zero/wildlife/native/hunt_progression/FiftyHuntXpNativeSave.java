package origins.huntxp;

import java.io.ByteArrayInputStream;
import java.io.IOException;
import java.lang.reflect.Method;
import java.nio.ByteBuffer;
import java.nio.channels.FileChannel;
import java.nio.file.Files;
import java.nio.file.LinkOption;
import java.nio.file.Path;
import java.nio.file.StandardOpenOption;
import java.nio.file.attribute.BasicFileAttributes;
import java.security.MessageDigest;
import java.util.HexFormat;
import java.util.IdentityHashMap;
import net.fabricmc.fabric.api.attachment.v1.AttachmentTarget;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import net.fabricmc.fabric.impl.attachment.AttachmentSerializingImpl;
import net.minecraft.class_2487;
import net.minecraft.class_2505;
import net.minecraft.class_2507;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_3324;
import net.minecraft.class_7225;

/** Persistent same-player XP marker and real native save boundary. No
 * registered authority, activation, scoreboard mirror or native victory. */
final class FiftyHuntXpNativeSave {
    static final String ID="origins:fifty_hunt_xp_profile";
    static final String LEGACY_ORIGIN="origins:fifty_origin_profile",CORRECTED_ORIGIN="origins:corrected_origin_profile";
    static final int LIMIT=8*1024*1024;
    record FirstService(java.util.UUID owner,java.util.UUID world,java.util.UUID deployment,java.util.UUID session,int realm,int role,int points,java.util.List<Integer> talents,String profileSha,String fileSha,long originRevision,class_2487 originWitness,java.util.Map<String,Object> selectedScope,String originBridgeSha,long issued,long expires,String originFreshSha,String originAttachment){
        FirstService{talents=java.util.List.copyOf(talents);originWitness=originWitness.method_10553();if(selectedScope!=null)selectedScope=java.util.Map.copyOf(selectedScope);}
        FirstService(java.util.UUID owner,java.util.UUID world,java.util.UUID deployment,java.util.UUID session,int realm,int role,int points,java.util.List<Integer> talents,String profileSha,String fileSha,long originRevision,class_2487 originWitness){this(owner,world,deployment,session,realm,role,points,talents,profileSha,fileSha,originRevision,originWitness,null,null,0,Long.MAX_VALUE,null,LEGACY_ORIGIN);}
        FirstService(java.util.UUID owner,java.util.UUID world,java.util.UUID deployment,java.util.UUID session,int realm,int role,int points,java.util.List<Integer> talents,String profileSha,String fileSha,long originRevision,class_2487 originWitness,java.util.Map<String,Object> selectedScope,String originBridgeSha,long issued,long expires){this(owner,world,deployment,session,realm,role,points,talents,profileSha,fileSha,originRevision,originWitness,selectedScope,originBridgeSha,issued,expires,null,LEGACY_ORIGIN);}
        boolean originAuthority(){return selectedScope==null?originBridgeSha==null&&originFreshSha==null&&LEGACY_ORIGIN.equals(originAttachment):
            LEGACY_ORIGIN.equals(originAttachment)&&FiftyHuntXpPersistentProfile.hex(originBridgeSha)&&originFreshSha==null||
            CORRECTED_ORIGIN.equals(originAttachment)&&originBridgeSha==null&&FiftyHuntXpPersistentProfile.hex(originFreshSha)&&!originFreshSha.equals(profileSha)&&!originFreshSha.equals(fileSha);}
        boolean validAt(long now){return originAuthority()&&(selectedScope==null?now>=0:issued>=0&&now>=issued&&now<expires&&expires-issued<=80);}

        @Override public class_2487 originWitness(){return originWitness.method_10553();}
        boolean exact(FiftyHuntXpPersistentProfile p){
            return p!=null&&p.valid()&&p.dungeonReward()&&originAuthority()&&(p.selected()?selectedScope!=null&&SelectedScopeMigration.corrected(selectedScope)&&selectedScope.equals(DungeonRewardCommitWire.scope(p)):selectedScope==null)&&p.revision()==1&&p.previousXp()==3&&p.previousLevel()==3&&p.previousPoints()==points&&p.xp()==4&&p.milestones()==1&&p.owner().equals(owner)&&p.world().equals(world)&&p.deployment().equals(deployment)&&p.session().equals(session)&&p.realm()==realm&&p.role()==role&&p.talents().equals(talents)&&originRevision==5&&FiftyHuntXpPersistentProfile.hex(profileSha)&&FiftyHuntXpPersistentProfile.hex(fileSha)&&!profileSha.equals(fileSha);
        }
    }
    record Ticket(FiftyHuntXpPersistentProfile mark,Path playerdata,class_7225.class_7874 registry,Thread gameThread,class_2487 inventoryWitness,class_2487 originWitness,String originAttachment){
        Ticket{inventoryWitness=inventoryWitness.method_10553();if(originWitness!=null)originWitness=originWitness.method_10553();}
        Ticket(FiftyHuntXpPersistentProfile mark,Path path,class_7225.class_7874 reg,Thread thread,class_2487 inv){this(mark,path,reg,thread,inv,null,null);}
        @Override public class_2487 inventoryWitness(){return inventoryWitness.method_10553();}
        @Override public class_2487 originWitness(){return originWitness==null?null:originWitness.method_10553();}
    }
    static final class DurableProof{
        private final FiftyHuntXpPersistentProfile mark;private final String playerFileSha;private final class_2487 originWitness;private final String originAttachment;
        private DurableProof(FiftyHuntXpPersistentProfile m,String h,class_2487 o,String originAttachment){mark=m;playerFileSha=h;originWitness=o==null?null:o.method_10553();this.originAttachment=originAttachment;}
        boolean exactOrigin(FirstService first){return first!=null&&originWitness!=null&&java.util.Objects.equals(originAttachment,first.originAttachment())&&originWitness.equals(first.originWitness());}
        FiftyHuntXpPersistentProfile mark(){return mark;}
        String playerFileSha(){return playerFileSha;}
    }
    // Inventory witness must come from independently captured exact native NBT.
    // Use a typed actor parameter, never a client-supplied inventory.
    interface NativeHost{
        boolean exactNativeVictoryAndFrozenProfile(class_3218 world,class_3222 player,FiftyHuntXpPersistentProfile before,FiftyHuntXpPersistentProfile after);
        default boolean exactSelectedScopeCurrent(class_3218 w,class_3222 player,FiftyHuntXpPersistentProfile profile){return false;}
        default boolean exactSelectedScopeMigrationAndFrozenProfile(class_3218 w,class_3222 player,FiftyHuntXpPersistentProfile before,FiftyHuntXpPersistentProfile after,SelectedScopeMigration.Permit permit){return false;}
        default boolean exactDungeonRewardFirstServiceAndFrozenProfile(class_3218 world,class_3222 player,FirstService first,FiftyHuntXpPersistentProfile after){return false;}
        default boolean exactDungeonRewardAndFrozenProfile(class_3218 world,class_3222 player,FiftyHuntXpPersistentProfile before,FiftyHuntXpPersistentProfile after){return false;}
        boolean freshFirstServiceEnrollment(class_3218 world,class_3222 player,FiftyHuntXpPersistentProfile after);
        Path playerdata(class_3218 world);
        class_2487 exactNativeInventoryWitness(class_3218 world,class_3222 player);
        boolean stillFrozen(Ticket ticket);
    }
    private final NativeHost host;
    private final AttachmentType<FiftyHuntXpPersistentProfile> type;
    private final Method save;
    private FiftyHuntXpNativeSave(NativeHost h,AttachmentType<FiftyHuntXpPersistentProfile> t,Method s){host=h;type=t;save=s;}
    static boolean descriptor(AttachmentType<FiftyHuntXpPersistentProfile> t){
        return t!=null&&t.identifier().toString().equals(ID)&&t.isPersistent()&&!t.isSynced()&&t.copyOnDeath()&&t.persistenceCodec()==FiftyHuntXpPersistentProfile.CODEC;
    }
    static FiftyHuntXpNativeSave candidateOnly(boolean enabled,NativeHost h,AttachmentType<FiftyHuntXpPersistentProfile> t)throws ReflectiveOperationException{
        if(!enabled)return new FiftyHuntXpNativeSave(null,null,null);
        if(h==null||!descriptor(t))throw new IllegalArgumentException("exact independent native receipt authority required");
        var method=class_3324.class.getDeclaredMethod("method_14577",class_3222.class);
        if(method.getReturnType()!=Void.TYPE||!method.trySetAccessible())throw new IllegalStateException("native player save ABI drift");
        return new FiftyHuntXpNativeSave(h,t,method);
    }
    static FiftyHuntXpPersistentProfile extract(class_2487 root,AttachmentType<FiftyHuntXpPersistentProfile> t,class_7225.class_7874 reg){
        if(root==null||!descriptor(t)||reg==null||!root.method_10573("fabric:attachments",10))return null;
        var holder=root.method_10562("fabric:attachments");if(!holder.method_10573(ID,10))return null;
        var only=new class_2487();only.method_10566(ID,holder.method_10580(ID));var isolated=new class_2487();isolated.method_10566("fabric:attachments",only);
        var decoded=AttachmentSerializingImpl.deserializeAttachmentData(isolated,reg);
        Object value=decoded==null?null:decoded.get(t);
        return value instanceof FiftyHuntXpPersistentProfile p&&p.valid()?p:null;
    }
    static class_2487 fixtureRoot(class_2487 root,FiftyHuntXpPersistentProfile mark,AttachmentType<FiftyHuntXpPersistentProfile> t,class_7225.class_7874 reg){
        if(!descriptor(t)||mark==null||!mark.valid())throw new IllegalArgumentException("fixture mark");
        var map=new IdentityHashMap<AttachmentType<?>,Object>();map.put(t,mark);
        var encoded=new class_2487();AttachmentSerializingImpl.serializeAttachmentData(encoded,reg,map);
        var holder=encoded.method_10562("fabric:attachments");if(!holder.method_10573(ID,10))throw new IllegalArgumentException("serializer skipped profile");
        var copy=root.method_10553();var retained=copy.method_10562("fabric:attachments");
        retained.method_10566(ID,holder.method_10580(ID));copy.method_10566("fabric:attachments",retained);
        if(!mark.equals(extract(copy,t,reg)))throw new IllegalArgumentException("profile roundtrip");
        return copy;
    }
    static boolean ownAndInventory(class_2487 root,FiftyHuntXpPersistentProfile mark,class_2487 witness){
        return root!=null&&witness!=null&&root.method_10573("DataVersion",3)&&root.method_10550("DataVersion")==3955
            &&root.method_25928("UUID")&&root.method_25926("UUID").equals(mark.owner())
            &&root.method_10573("Inventory",9)&&witness.method_10573("Inventory",9)
            &&root.method_10580("Inventory").equals(witness.method_10580("Inventory"))
            &&root.method_10573("SelectedItemSlot",3)&&witness.method_10573("SelectedItemSlot",3)
            &&root.method_10550("SelectedItemSlot")==witness.method_10550("SelectedItemSlot");
    }
    static boolean next(FiftyHuntXpPersistentProfile before,FiftyHuntXpPersistentProfile after){
        if(after==null||!after.valid()||after.migration())return false;
        if(before==null)return !after.dungeonReward()&&after.revision()==1&&after.previousXp()==3&&after.previousLevel()==3;
        return before.valid()&&before.owner().equals(after.owner())&&before.world().equals(after.world())
            &&before.geometry().equals(after.geometry())&&before.stage().equals(after.stage())&&before.deployment().equals(after.deployment())&&before.packset().equals(after.packset())&&before.policy().equals(after.policy())&&before.realm()==after.realm()&&before.role()==after.role()&&before.revision()+1==after.revision()
            &&before.xp()==after.previousXp()&&before.level()==after.previousLevel()
            &&after.previousPoints()<=before.points()&&(!after.dungeonReward()||(after.previousPoints()==before.points()&&after.talents().equals(before.talents())))&&after.milestones()>=before.milestones()
            &&!before.claim().equals(after.claim())&&!before.terminal().equals(after.terminal())&&(!before.slot().equals(after.slot())||before.generation()<after.generation());
    }
    private static boolean safe(Path p)throws IOException{
        return p!=null&&p.isAbsolute()&&p.equals(p.normalize())&&p.getFileName().toString().equals("playerdata")
            &&p.toRealPath().equals(p)&&Files.isDirectory(p,LinkOption.NOFOLLOW_LINKS);
    }
    static DurableProof readback(Path directory,FiftyHuntXpPersistentProfile expected,class_2487 witness,
            AttachmentType<FiftyHuntXpPersistentProfile> t,class_7225.class_7874 reg)throws Exception{return readback(directory,expected,witness,t,reg,null);}
    static DurableProof readback(Path directory,FiftyHuntXpPersistentProfile expected,class_2487 witness,AttachmentType<FiftyHuntXpPersistentProfile> t,class_7225.class_7874 reg,class_2487 originWitness)throws Exception{return readback(directory,expected,witness,t,reg,originWitness,originWitness==null?null:LEGACY_ORIGIN);}
    static DurableProof readback(Path directory,FiftyHuntXpPersistentProfile expected,class_2487 witness,AttachmentType<FiftyHuntXpPersistentProfile> t,class_7225.class_7874 reg,class_2487 originWitness,String originAttachment)throws Exception{
        if((originWitness==null)!=(originAttachment==null)||originAttachment!=null&&!LEGACY_ORIGIN.equals(originAttachment)&&!CORRECTED_ORIGIN.equals(originAttachment)||CORRECTED_ORIGIN.equals(originAttachment)&&(expected==null||!expected.selected()))return null;
        if(!safe(directory)||expected==null||!expected.valid()||!descriptor(t))return null;
        Path p=directory.resolve(expected.owner()+".dat");
        if(!Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS)||!p.toRealPath().equals(p)
                ||!Integer.valueOf(1).equals(Files.getAttribute(p,"unix:nlink",LinkOption.NOFOLLOW_LINKS)))return null;
        var pre=Files.readAttributes(p,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);
        if(pre.fileKey()==null||pre.size()<1||pre.size()>LIMIT)return null;
        byte[] raw;
        try(var ch=FileChannel.open(p,StandardOpenOption.READ,StandardOpenOption.WRITE,LinkOption.NOFOLLOW_LINKS)){
            ch.force(true);if(ch.size()!=pre.size())return null;var b=ByteBuffer.allocate((int)pre.size());
            while(b.hasRemaining())if(ch.read(b)<0)return null;
            if(ch.size()!=pre.size())return null;raw=b.array();
        }
        try(var dir=FileChannel.open(directory,StandardOpenOption.READ)){dir.force(true);}
        var post=Files.readAttributes(p,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);
        if(!pre.fileKey().equals(post.fileKey())||pre.size()!=post.size()||!pre.lastModifiedTime().equals(post.lastModifiedTime())
            ||!java.util.Arrays.equals(raw,Files.readAllBytes(p)))return null;
        var root=class_2507.method_10629(new ByteArrayInputStream(raw),class_2505.method_53899(LIMIT));
        if(!ownAndInventory(root,expected,witness)||!expected.equals(extract(root,t,reg)))return null;
        var origins=root.method_10562("fabric:attachments").method_10541();if(origins.contains(LEGACY_ORIGIN)&&origins.contains(CORRECTED_ORIGIN))return null;
        if(originWitness!=null){
            if(!root.method_10573("fabric:attachments",10))return null;var attachments=root.method_10562("fabric:attachments");
            if(!originWitness.equals(attachments.method_10580(originAttachment))||attachments.method_10541().contains(LEGACY_ORIGIN.equals(originAttachment)?CORRECTED_ORIGIN:LEGACY_ORIGIN))return null;
        }
        return new DurableProof(expected,HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(raw)),originWitness,originAttachment);
    }
    /** Native write only under independently frozen and authenticated profile,
     * no XP scoreboard change, no automatic retry of uncertain outcomes. */
    Ticket beginNativeSave(class_3218 world,class_3222 player,FiftyHuntXpPersistentProfile expected)throws Exception{
        return begin(world,player,expected,false,null);
    }
    Ticket beginDungeonRewardSave(class_3218 world,class_3222 player,FiftyHuntXpPersistentProfile expected)throws Exception{
        return begin(world,player,expected,true,null);
    }
    Ticket beginDungeonRewardFirstServiceSave(class_3218 world,class_3222 player,FirstService first,FiftyHuntXpPersistentProfile expected)throws Exception{
        if(first==null)return null;return begin(world,player,expected,true,first);
    }
    private Ticket begin(class_3218 world,class_3222 player,FiftyHuntXpPersistentProfile expected,boolean reward,FirstService first)throws Exception{
        if(host==null||world==null||player==null||expected==null||expected.migration()||expected.dungeonReward()!=reward||!player.method_5667().equals(expected.owner()))return null;
        var server=world.method_8503();
        if(!server.method_18854()||!server.method_3828()||!server.method_43500()||server.method_3724()||player.method_37908()!=world
            ||server.method_3760().method_14602(player.method_5667())!=player||!player.method_5805()||player.method_45163()==null||!expected.session().equals(player.method_45163().comp_1085()))return null;
        var actor=(AttachmentTarget)player;var before=actor.getAttached(type);
        if(expected.selected()&&!host.exactSelectedScopeCurrent(world,player,expected))return null;
        if(first!=null){
            if(!reward||before!=null||!first.exact(expected)||!first.validAt(world.method_8510())||!host.exactDungeonRewardFirstServiceAndFrozenProfile(world,player,first,expected))return null;
        }else{
            if(!next(before,expected)||before==null&&(reward||!host.freshFirstServiceEnrollment(world,player,expected)))return null;
            if(reward){
                if(before==null||before.points()!=expected.previousPoints()||!before.talents().equals(expected.talents())||!host.exactDungeonRewardAndFrozenProfile(world,player,before,expected))return null;
            }else if(!host.exactNativeVictoryAndFrozenProfile(world,player,before,expected))return null;
        }
        Path dir=host.playerdata(world);var witness=host.exactNativeInventoryWitness(world,player);
        if(!safe(dir)||witness==null||!witness.method_10573("Inventory",9)||!witness.method_10573("SelectedItemSlot",3))return null;
        var ticket=new Ticket(expected,dir,world.method_30349(),Thread.currentThread(),witness.method_10553(),first==null?null:first.originWitness(),first==null?null:first.originAttachment());
        if(!host.stillFrozen(ticket)||first!=null&&(!first.validAt(world.method_8510())||!host.exactDungeonRewardFirstServiceAndFrozenProfile(world,player,first,expected)))return null;
        actor.setAttached(type,expected);
        if(!expected.equals(actor.getAttached(type))||!host.stillFrozen(ticket))throw new IllegalStateException("uncertain XP attachment write; keep held");
        save.invoke(server.method_3760(),player);
        return ticket;
    }
    Ticket beginSelectedScopeMigration(class_3218 world,class_3222 player,DurableProof previous,FiftyHuntXpPersistentProfile expected,SelectedScopeMigration.Permit permit)throws Exception{
        if(host==null||world==null||player==null||previous==null||expected==null||!SelectedScopeMigration.exact(previous,expected,permit,world.method_8510())||!player.method_5667().equals(expected.owner()))return null;
        var server=world.method_8503();if(!server.method_18854()||!server.method_3828()||!server.method_43500()||server.method_3724()||player.method_37908()!=world||server.method_3760().method_14602(player.method_5667())!=player||!player.method_5805()||player.method_45163()==null||!expected.session().equals(player.method_45163().comp_1085()))return null;
        var actor=(AttachmentTarget)player;var before=actor.getAttached(type);
        if(!previous.mark().equals(before)||!host.exactSelectedScopeCurrent(world,player,expected)||!host.exactSelectedScopeMigrationAndFrozenProfile(world,player,before,expected,permit))return null;
        Path dir=host.playerdata(world);var witness=host.exactNativeInventoryWitness(world,player);if(!safe(dir)||witness==null||!witness.method_10573("Inventory",9)||!witness.method_10573("SelectedItemSlot",3))return null;
        var ticket=new Ticket(expected,dir,world.method_30349(),Thread.currentThread(),witness);
        if(!host.stillFrozen(ticket)||!host.exactSelectedScopeMigrationAndFrozenProfile(world,player,before,expected,permit))return null;
        actor.setAttached(type,expected);if(!expected.equals(actor.getAttached(type))||!host.stillFrozen(ticket))throw new IllegalStateException("uncertain selected scope migration; keep held");
        save.invoke(server.method_3760(),player);return ticket;
    }
    DurableProof verifyOffThread(Ticket ticket)throws Exception{
        if(host==null||ticket==null||Thread.currentThread()==ticket.gameThread||!host.stillFrozen(ticket))return null;
        var p=readback(ticket.playerdata,ticket.mark,ticket.inventoryWitness,type,ticket.registry,ticket.originWitness,ticket.originAttachment);
        return host.stillFrozen(ticket)?p:null;
    }
}
