package origins.huntxp;
import java.nio.file.Files;
import java.util.List;
import java.util.UUID;
import net.fabricmc.fabric.api.attachment.v1.AttachmentRegistry;
import net.minecraft.class_155;
import net.minecraft.class_2487;
import net.minecraft.class_2499;
import net.minecraft.class_2507;
import net.minecraft.class_2960;
import net.minecraft.class_2966;
import net.minecraft.class_7887;
final class FiftyHuntXpNativeTest{
    static int cases;static void need(boolean x){if(!x)throw new AssertionError("case "+cases);cases++;}
    static UUID u(int i){return new UUID(0,i);}
    static FiftyHuntXpPersistentProfile mark(int rev,int xp,int prev,int ms,String reason,String slot,int realm,long gen,String stage){
        return new FiftyHuntXpPersistentProfile(u(1),u(2),u(9),u(3),Integer.toHexString(rev+1).repeat(64),Integer.toHexString(rev+5).repeat(64),slot,gen,FiftyHuntXpPersistentProfile.GEOMETRY,stage,FiftyHuntXpPersistentProfile.PACKSET,FiftyHuntXpPersistentProfile.POLICY,realm,2,xp,HuntXpPersistentProfile.level(xp),HuntXpPersistentProfile.level(xp)-1,List.of(0,0,0,0),ms,rev,prev,HuntXpPersistentProfile.level(prev),HuntXpPersistentProfile.level(prev)-1,reason);
    }
    static FiftyHuntXpPersistentProfile m(int rev,int xp,int prev,int ms,String reason){return mark(rev,xp,prev,ms,reason,"frostpine-hollow/bed-01",1,rev,FiftyHuntXpPersistentProfile.STAGE);}
    public static void main(String[] args)throws Exception{
        class_155.method_36208();class_2966.method_12851();var reg=class_7887.method_46817();
        var type=AttachmentRegistry.<FiftyHuntXpPersistentProfile>create(class_2960.method_60654(FiftyHuntXpNativeSave.ID),b->b.persistent(FiftyHuntXpPersistentProfile.CODEC).copyOnDeath());
        need(FiftyHuntXpNativeSave.descriptor(type)&&FiftyHuntXpPersistentProfile.SITES.size()==50);
        var first=m(1,4,3,0,"EARNED");var second=m(2,5,4,0,"EARNED");var gated=m(3,5,5,0,"MILESTONE_REQUIRED");var unlocked=m(4,6,5,1,"EARNED");
        need(first.valid()&&FiftyHuntXpNativeSave.next(null,first));need(second.valid()&&FiftyHuntXpNativeSave.next(first,second));need(gated.valid()&&FiftyHuntXpNativeSave.next(second,gated));need(unlocked.valid()&&FiftyHuntXpNativeSave.next(gated,unlocked));
        need(!m(3,6,5,0,"EARNED").valid());need(!m(3,5,5,0,"LEVEL_RANGE").valid());need(!FiftyHuntXpNativeSave.next(first,first));need(!FiftyHuntXpNativeSave.next(null,second));
        need(!mark(1,4,3,0,"EARNED","frostpine-hollow/bed-01",2,1,FiftyHuntXpPersistentProfile.STAGE).valid());
        need(!mark(1,4,3,0,"EARNED","frostpine-hollow/bed-01",1,1,HuntXpPersistentProfile.WORKSHOP_STAGE).valid());
        need(!mark(1,4,3,0,"EARNED","unknown/bed-01",1,1,FiftyHuntXpPersistentProfile.STAGE).valid());
        var root=new class_2487();root.method_10569("DataVersion",3955);root.method_25927("UUID",u(1));root.method_10569("SelectedItemSlot",0);root.method_10566("Inventory",new class_2499());
        var sealed=FiftyHuntXpNativeSave.fixtureRoot(root,unlocked,type,reg);need(unlocked.equals(FiftyHuntXpNativeSave.extract(sealed,type,reg)));
        var folder=Files.createTempDirectory("origins-fifty-xp-");var directory=Files.createDirectory(folder.resolve("playerdata")).toRealPath();var file=directory.resolve(u(1)+".dat");
        try{try(var out=Files.newOutputStream(file)){class_2507.method_10634(sealed,out);}need(FiftyHuntXpNativeSave.readback(directory,unlocked,root,type,reg)!=null);need(FiftyHuntXpNativeSave.readback(directory,gated,root,type,reg)==null);
            var wrong=sealed.method_10553();wrong.method_10569("SelectedItemSlot",1);try(var out=Files.newOutputStream(file)){class_2507.method_10634(wrong,out);}need(FiftyHuntXpNativeSave.readback(directory,unlocked,root,type,reg)==null);
            var reward=mark(4,6,5,1,"DUNGEON_REWARD","dungeon/moraine",1,1,FiftyHuntXpPersistentProfile.STAGE);
            var later=m(5,7,6,1,"EARNED");
            need(reward.valid()&&FiftyHuntXpNativeSave.next(gated,reward)&&FiftyHuntXpNativeSave.next(reward,later)&&!FiftyHuntXpNativeSave.next(null,reward));
            need(!mark(4,7,5,1,"DUNGEON_REWARD","dungeon/moraine",1,1,FiftyHuntXpPersistentProfile.STAGE).valid());
            need(!mark(4,6,5,1,"DUNGEON_REWARD","dungeon/reedglass",1,1,FiftyHuntXpPersistentProfile.STAGE).valid());
            need(!mark(4,6,5,1,"DUNGEON_REWARD","dungeon/moraine",1,2,FiftyHuntXpPersistentProfile.STAGE).valid());
            try(var out=Files.newOutputStream(file)){class_2507.method_10634(FiftyHuntXpNativeSave.fixtureRoot(root,gated,type,reg),out);}
            var previous=FiftyHuntXpNativeSave.readback(directory,gated,root,type,reg);need(previous!=null);
            try(var out=Files.newOutputStream(file)){class_2507.method_10634(FiftyHuntXpNativeSave.fixtureRoot(root,reward,type,reg),out);}
            var after=FiftyHuntXpNativeSave.readback(directory,reward,root,type,reg);need(after!=null&&FiftyHuntXpNativeSave.readback(directory,gated,root,type,reg)==null);
            var marker=DungeonRewardCommitWire.canonical(DungeonRewardCommitWire.marker(gated,reward,previous.playerFileSha()));var rewardKey=new byte[32];java.util.Arrays.fill(rewardKey,(byte)77);
            var receipt=DungeonRewardCommitWire.saved(previous,after,marker,u(21),300,rewardKey);need(receipt!=null&&new String(receipt.raw(),java.nio.charset.StandardCharsets.US_ASCII).contains("ORIGINS-STAGE33-DUNGEON-REWARD-SAVED-V1"));
            if(args.length==1){
                var fixture=java.nio.file.Path.of(args[0]);Files.createDirectories(fixture);
                Files.write(fixture.resolve("marker.json"),marker);Files.write(fixture.resolve("receipt.json"),receipt.raw());Files.writeString(fixture.resolve("receipt.hmac"),receipt.mac());
            }
            need(DungeonRewardCommitWire.saved(previous,after,new byte[]{1},u(21),300,rewardKey)==null);need(DungeonRewardCommitWire.saved(previous,after,marker,u(1),300,rewardKey)==null);
            boolean wrongWire=false;try{FiftyHuntXpCommitWire.payload(reward,"f".repeat(64));}catch(IllegalArgumentException e){wrongWire=true;}need(wrongWire);
            need(FiftyHuntXpNativeSave.candidateOnly(false,null,null).beginDungeonRewardSave(null,null,null)==null);
            need(FiftyHuntXpNativeSave.candidateOnly(false,null,null).beginNativeSave(null,null,null)==null);
        }finally{Files.deleteIfExists(file);Files.deleteIfExists(directory);Files.deleteIfExists(folder);}
        String wire=FiftyHuntXpCommitWire.payload(first,"f".repeat(64));need(wire.split("\\|").length==26&&wire.contains(FiftyHuntXpPersistentProfile.STAGE));
        byte[] key=new byte[32];for(int i=0;i<key.length;i++)key[i]=(byte)(i+1);
        need(java.util.HexFormat.of().formatHex(java.security.MessageDigest.getInstance("SHA-256").digest(wire.getBytes(java.nio.charset.StandardCharsets.US_ASCII))).equals("89c8537c22b650de9be87692b859640f709a87e370dd3518d823b1b7dc1ada91"));
        need(HuntXpCommitWire.mac(wire,key).equals("e479cb2468ded94e65cc45b1005e4a2dd283476f42fceb91aed2e4b92a361017"));
        need(FiftyHuntXpCommitWire.sign(null,null,new byte[32])==null);
        System.out.println("PASS "+cases+" native stage33 separate attachment, exact site progression, save readback, wire and old scope refusal; no live save");
    }
}
