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

final class HuntXpNativeSaveTest{
    static int n;
    static void need(boolean x){n++;if(!x)throw new AssertionError("case "+n);}
    static UUID u(int i){return new UUID(0,i);}
    static HuntXpPersistentProfile mark(int nonce,int rev,int xp,int prev,int ms,String reason){
        return new HuntXpPersistentProfile(u(1),u(2),u(nonce),u(nonce+1),u(nonce+2),u(3),u(nonce+3),"F028",HuntXpPersistentProfile.level(prev),HuntXpPersistentProfile.GEOMETRY,HuntXpPersistentProfile.STAGE,1,2,xp,HuntXpPersistentProfile.level(xp),HuntXpPersistentProfile.level(xp)-1,
            List.of(0,0,0,0),ms,rev,prev,HuntXpPersistentProfile.level(prev),HuntXpPersistentProfile.level(prev)-1,reason);
    }
    public static void main(String[] a)throws Exception{
        class_155.method_36208();class_2966.method_12851();var reg=class_7887.method_46817();
        var type=AttachmentRegistry.<HuntXpPersistentProfile>create(class_2960.method_60654(HuntXpNativeSave.ID),b->b.persistent(HuntXpPersistentProfile.CODEC).copyOnDeath());
        need(HuntXpNativeSave.descriptor(type));
        var first=mark(10,1,4,3,0,"EARNED");need(first.valid()&&HuntXpNativeSave.next(null,first));
        var second=mark(20,2,5,4,0,"EARNED");need(second.valid()&&HuntXpNativeSave.next(first,second));
        var gated=mark(30,3,5,5,0,"MILESTONE_REQUIRED");need(gated.valid()&&HuntXpNativeSave.next(second,gated));
        var unlocked=mark(40,4,6,5,1,"EARNED");need(unlocked.valid()&&HuntXpNativeSave.next(gated,unlocked));
        need(!mark(40,4,6,5,0,"EARNED").valid());need(!mark(40,4,7,5,1,"EARNED").valid());
        need(!HuntXpNativeSave.next(first,first));need(!HuntXpNativeSave.next(first,unlocked));need(!HuntXpNativeSave.next(null,second));
        var root=new class_2487();root.method_10569("DataVersion",3955);root.method_25927("UUID",u(1));root.method_10569("SelectedItemSlot",0);
        root.method_10566("Inventory",new class_2499());
        var sealed=HuntXpNativeSave.fixtureRoot(root,unlocked,type,reg);
        need(HuntXpNativeSave.extract(sealed,type,reg).equals(unlocked));
        var folder=Files.createTempDirectory("origins-hunt-xp-save-");var directory=Files.createDirectory(folder.resolve("playerdata")).toRealPath();
        var file=directory.resolve(u(1)+".dat");
        try{
            try(var out=Files.newOutputStream(file)){class_2507.method_10634(sealed,out);}
            need(HuntXpNativeSave.readback(directory,unlocked,root,type,reg)!=null);
            need(HuntXpNativeSave.readback(directory,gated,root,type,reg)==null);
            var wrong=sealed.method_10553();wrong.method_10569("SelectedItemSlot",1);
            try(var out=Files.newOutputStream(file)){class_2507.method_10634(wrong,out);}
            need(HuntXpNativeSave.readback(directory,unlocked,root,type,reg)==null);
            try(var out=Files.newOutputStream(file)){class_2507.method_10634(root,out);}
            need(HuntXpNativeSave.readback(directory,unlocked,root,type,reg)==null);
            try(var out=Files.newOutputStream(file)){class_2507.method_10634(sealed,out);}
            var alias=directory.resolve("alias.dat");Files.createLink(alias,file);need(HuntXpNativeSave.readback(directory,unlocked,root,type,reg)==null);Files.delete(alias);
            need(HuntXpNativeSave.candidateOnly(false,null,null).beginNativeSave(null,null,null)==null);
        }finally{Files.deleteIfExists(file);Files.deleteIfExists(directory);Files.deleteIfExists(folder);}
        System.out.println("PASS "+n+" exact native XP curve/milestone/receipt/Fabric compressed same-player fixture and no inventory change; no live save");
    }
}
