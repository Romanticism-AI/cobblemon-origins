package origins.nativeproof;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.UUID;
import net.minecraft.class_2487;
import net.minecraft.class_2499;
import net.minecraft.class_2507;

/** Synthetic schema fixture using released vanilla NBT writer, never a real
 * Cobblemon store or capture; only a fresh private test directory accepted. */
public final class NativeCaptureArtifactFixture {
    private static final UUID ACCOUNT=new UUID(1,5),SPECIMEN=new UUID(1,6);
    private static class_2487 member(){
        var n=new class_2487();
        n.method_25927("UUID",SPECIMEN);
        n.method_10582("Species","cobblemon:pidgey");
        n.method_10582("FormId","normal");
        n.method_10569("Level",2);
        n.method_10582("CaughtBall","cobblemon:poke_ball");
        n.method_10582("PokemonOriginalTrainerType","PLAYER");
        n.method_10582("PokemonOriginalTrainer",ACCOUNT.toString());
        return n;
    }
    public static void main(String[] args)throws Exception{
        if(args.length!=1)throw new IllegalArgumentException("one fresh test directory");
        Path root=Path.of(args[0]);
        if(!Files.isDirectory(root))throw new IllegalArgumentException("fresh fixture only");
        try(var entries=Files.list(root)){if(entries.findAny().isPresent())throw new IllegalArgumentException("fresh fixture only");}
        String name=ACCOUNT.toString(),prefix=name.substring(0,2);
        var level=new class_2487();var data=new class_2487();data.method_10569("DataVersion",3955);level.method_10566("Data",data);
        var party=new class_2487();party.method_10569("SlotCount",6);
        var pc=new class_2487();pc.method_10575("BoxCount",(short)1);pc.method_10556("BoxCountLocked",false);
        pc.method_10566("BackupStore",new class_2487());pc.method_10566("UnlockedWallpapers",new class_2499());pc.method_10566("UnseenWallpapers",new class_2499());
        var box=new class_2487();box.method_10582("BoxWallpaper","cobblemon:default");box.method_10566("Slot4",member());pc.method_10566("Box0",box);
        var p=root.resolve("pokemon/playerpartystore").resolve(prefix);var c=root.resolve("pokemon/pcstore").resolve(prefix);
        Files.createDirectories(p);Files.createDirectories(c);
        class_2507.method_30614(level,root.resolve("level.dat"));class_2507.method_30614(party,p.resolve(name+".dat"));
        class_2507.method_30614(pc,c.resolve(name+".dat"));
    }
}
