package origins.fishing;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.attribute.PosixFilePermissions;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.UUID;
import java.util.concurrent.TimeUnit;
import static origins.fishing.PrivateReelBurnStore.Result.*;

final class PrivateReelBurnStoreTest {
    private static final varFileMode PRIVATE=new varFileMode();
    private static final class varFileMode {
        final java.nio.file.attribute.FileAttribute<?> value=
            PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rw-------"));
    }
    private static void need(boolean value,String label) {
        if(!value) throw new AssertionError(label);
    }
    private static void rejects(RunnableIo fn,String label) throws Exception {
        try { fn.run(); throw new AssertionError(label); } catch(IOException expected) {}
    }
    @FunctionalInterface interface RunnableIo { void run() throws Exception; }
    private static Path entry(Path root,UUID bobber) { return root.resolve("float-"+bobber); }
    private static Process child(String mode,Path root,UUID world,UUID bobber,Path gate) throws IOException {
        return new ProcessBuilder(Path.of(System.getProperty("java.home"),"bin","java").toString(),
            "-cp",System.getProperty("java.class.path"),PrivateReelBurnStoreTest.class.getName(),mode,
            root.toString(),world.toString(),bobber.toString(),gate.toString()).redirectErrorStream(true).start();
    }
    public static void main(String[] args) throws Exception {
        if(args.length>0) {
            Path root=Path.of(args[1]), gate=Path.of(args[4]);
            UUID world=UUID.fromString(args[2]), floatId=UUID.fromString(args[3]);
            if(args[0].equals("prepare-and-stop")) {
                Files.createFile(entry(root,floatId),PRIVATE.value);
                Runtime.getRuntime().halt(37); // no successful return, flush or close from the child
            }
            var store=PrivateReelBurnStore.open(root,world,true);
            long until=System.nanoTime()+TimeUnit.SECONDS.toNanos(9);
            while(!Files.exists(gate) && System.nanoTime()<until) Thread.sleep(2);
            need(Files.exists(gate),"race gate not published");
            System.out.println(store.burn(world,floatId));
            return;
        }
        Path tmp=Files.createTempDirectory("origins-private-reel-ledger-");
        try {
            Path root=tmp.resolve("immutable");
            UUID world=UUID.randomUUID(), wrong=UUID.randomUUID(), floatId=UUID.randomUUID();
            rejects(()->PrivateReelBurnStore.open(root,world,true),"missing root did not fail closed");
            rejects(()->PrivateReelBurnStore.provision(root,world,false),"unattested FS accepted");
            PrivateReelBurnStore.provision(root,world,true);
            rejects(()->PrivateReelBurnStore.provision(root,world,true),"re-provision accepted");
            rejects(()->PrivateReelBurnStore.open(root,wrong,true),"wrong deployment accepted");
            rejects(()->PrivateReelBurnStore.open(root,world,false),"unattested reopen accepted");
            var first=PrivateReelBurnStore.open(root,world,true);
            need(first.burn(wrong,floatId)==REFUSED && !Files.exists(entry(root,floatId)),"wrong scope mutated store");
            need(first.burn(world,new UUID(0,0))==REFUSED,"null-equivalent UUID accepted");
            need(first.burn(world,floatId)==DURABLY_BURNED,"fresh valid float not burned");
            need(PrivateReelBurnStore.open(root,world,true).burn(world,floatId)==ALREADY_BURNED,"reopen replay");
            Path newroot=tmp.resolve("second-world");
            PrivateReelBurnStore.provision(newroot,wrong,true);
            need(PrivateReelBurnStore.open(newroot,wrong,true).burn(wrong,floatId)==DURABLY_BURNED,"world scopes mixed");

            UUID raced=UUID.randomUUID(); Path gate=tmp.resolve("go");
            var tasks=new ArrayList<Process>();
            try {
                for(int j=0;j<7;j++) tasks.add(child("race",root,world,raced,gate));
                Files.createFile(gate);
                int winners=0;
                for(var process:tasks) {
                    need(process.waitFor(12,TimeUnit.SECONDS) && process.exitValue()==0,"race process failed");
                    var verdict=new String(process.getInputStream().readAllBytes(),java.nio.charset.StandardCharsets.UTF_8).strip();
                    if(verdict.equals("DURABLY_BURNED")) winners++;
                    else need(verdict.equals("ALREADY_BURNED"),"wrong race verdict: "+verdict);
                }
                need(winners==1,"cross-process winners: "+winners);
            } finally { for(var process:tasks) if(process.isAlive()) process.destroyForcibly(); }

            UUID crashed=UUID.randomUUID();
            var process=child("prepare-and-stop",root,world,crashed,gate);
            need(process.waitFor(10,TimeUnit.SECONDS) && process.exitValue()==37,"abrupt writer did not exit");
            need(PrivateReelBurnStore.open(root,world,true).burn(world,crashed)==ALREADY_BURNED,
                "surviving interrupted marker was mistaken for unused");

            UUID malformed=UUID.randomUUID();
            Files.createFile(entry(root,malformed),PRIVATE.value);
            Files.writeString(entry(root,malformed),"unexpected material");
            need(first.burn(world,malformed)==REFUSED,"nonempty record ambiguous");
            UUID symlink=UUID.randomUUID();
            Files.createSymbolicLink(entry(root,symlink),tmp.resolve("missing-target"));
            need(first.burn(world,symlink)==REFUSED && Files.isSymbolicLink(entry(root,symlink)),"unsafe marker modified");
            Path alias=tmp.resolve("alias");
            Files.createSymbolicLink(alias,root);
            rejects(()->PrivateReelBurnStore.open(alias,world,true),"unsafe namespace link accepted");
            Path partial=tmp.resolve("partial");
            Files.createDirectory(partial,PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rwx------")));
            Files.createFile(partial.resolve("deployment.v1"),PRIVATE.value);
            rejects(()->PrivateReelBurnStore.open(partial,world,true),"incomplete manifest accepted");
            Path changed=root.resolve("deployment.v1");
            Files.writeString(changed,"broken");
            need(first.burn(world,UUID.randomUUID())==REFUSED,"changed manifest not noticed");
            System.out.println("PASS: explicit provisioning, absent/unsafe/partial/mismatched namespace, restart replay, separate world, seven processes one winner, abrupt preparation fail-closed, corrupt and symlink record refusal");
        } finally {
            try(var files=Files.walk(tmp)) {
                for(Path p:files.sorted(Comparator.reverseOrder()).toList()) Files.deleteIfExists(p);
            }
        }
    }
}
