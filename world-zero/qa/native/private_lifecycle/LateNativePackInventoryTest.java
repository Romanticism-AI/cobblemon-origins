package origins.qa.lifecycle;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Collections;
import java.util.HashSet;
import java.util.List;
import java.util.zip.ZipFile;
import static origins.qa.lifecycle.LateNativePackInventory.*;

final class LateNativePackInventoryTest{
    static int n;
    static void need(boolean x){n++;if(!x)throw new AssertionError("case "+n);}
    public static void main(String[] args)throws Exception{
        var approved=new ArrayList<String>();approved.add("vanilla");approved.add("fabric");approved.addAll(FILE_IDS);
        need(FILES.size()==31&&exactOrder(approved,approved,approved,approved));
        var wrong=new ArrayList<>(approved);Collections.swap(wrong,2,3);need(!exactOrder(approved,wrong,wrong,approved));need(!exactOrder(approved,wrong,wrong,wrong));
        var old=new ArrayList<>(approved);old.remove(2);old.remove(2);need(!exactOrder(old,old,old,old));
        var extra=new ArrayList<>(approved);extra.add("file/unreviewed.zip");need(!exactOrder(extra,approved,approved,approved));
        var enabled=new ArrayList<>(approved);enabled.remove("fabric");need(!exactOrder(approved,enabled,enabled,approved));
        enabled.add("vanilla");need(!exactOrder(approved,enabled,enabled,enabled));
        need(observe(null,null,approved,0)==null);
        if(args.length>0){
            var root=Files.createTempDirectory("origins-late-pack-inventory").toRealPath();
            try(var z=new ZipFile(args[0])){
                for(var p:FILE_IDS){
                    var name=p.substring(5);
                    try(var in=z.getInputStream(z.getEntry("ORIGINS-Staged-Late-Commercial-OFF/datapacks/"+name))){Files.copy(in,root.resolve(name));}
                }
                var w=scanOffThread(root);need(w.exact()&&w.directory().equals(root));
                var f=root.resolve(FILE_IDS.getFirst().substring(5));byte[] raw=Files.readAllBytes(f);
                var x=root.resolve("extra.zip");Files.write(x,new byte[]{0});
                try{scanOffThread(root);throw new AssertionError("extra file");}catch(IOException expected){n++;}Files.delete(x);
                Files.write(f,new byte[]{0});
                try{scanOffThread(root);throw new AssertionError("wrong byte");}catch(IOException expected){n++;}Files.write(f,raw);
                Path alias=root.resolveSibling(root.getFileName()+"-alias");Files.createLink(alias,f);
                try{scanOffThread(root);throw new AssertionError("hardlink");}catch(IOException expected){n++;}finally{Files.delete(alias);}
                Files.delete(f);Files.createSymbolicLink(f,Path.of(args[0]).toAbsolutePath());
                try{scanOffThread(root);throw new AssertionError("symlink");}catch(IOException expected){n++;}
            }finally{try(var list=Files.list(root)){for(var p:list.toList())Files.delete(p);}Files.delete(root);}
        }
        System.out.println("PASS "+n+" exact file pack/order read-only custody conditions; no native loaded profile observed");
    }
}
