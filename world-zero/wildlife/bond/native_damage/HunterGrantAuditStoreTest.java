package origins.partybond.root;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.attribute.PosixFilePermissions;
import java.util.Comparator;
import java.util.UUID;
import static origins.partybond.root.HunterGrantAuditStore.Change;
import static origins.partybond.root.HunterGrantAuditStore.Status;

final class HunterGrantAuditStoreTest {
    private static int n;
    private static void need(boolean pass){if(!pass)throw new AssertionError("case "+(n+1));n++;}
    private static UUID id(int x){return new UUID(0,x);}
    private static HunterGrantAudit.Proposal row(int boot,int session,int encounter,int request,int tick,int expires) {
        return new HunterGrantAudit.Proposal(id(1),id(boot),id(session),id(4),id(5),id(6),id(7),id(encounter),
            id(request),id(10),tick,expires,HunterGrantAudit.Requested.FLYING);
    }
    public static void main(String[] args)throws IOException,InterruptedException {
        if(args.length==2){
            var store=HunterGrantAuditStore.open(Path.of(args[1]),id(1),true);
            var exact=row(2,3,8,9,100,400);
            var differentBoot=row(12,13,8,9,1,301);
            var state=args[0].equals("blocked")?Status.PROPOSED_BLOCKED:Status.RETIRED;
            if(store.inspect(exact)!=state||store.inspect(differentBoot)!=Status.REFUSED
                ||store.record(differentBoot)!=Change.REFUSED)
                throw new AssertionError("new JVM restored or rewrote prior proposal");
            return;
        }
        if(args.length!=0)throw new IllegalArgumentException("test or child fixture mode");
        var top=Files.createTempDirectory(Path.of("."),"hunter-proposal-test-",
            PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rwx------")));
        try{
            var p=top.resolve("audit");
            var one=row(2,3,8,9,100,400);
            need(HunterGrantAudit.parse(one.canonical()).equals(one));
            need(HunterGrantAudit.parse(new byte[HunterGrantAudit.ROW_BYTES])==null);
            need(HunterGrantAudit.parse(new byte[3])==null);
            need(!row(0,3,8,9,100,400).valid()&&!row(1,3,8,9,100,400).valid());
            need(!row(2,3,8,9,100,100).valid()&&!row(2,3,8,9,100,1301).valid());
            try{HunterGrantAuditStore.open(p,id(1),true);throw new AssertionError("implicit create");}
            catch(IOException expected){need(!Files.exists(p));}
            HunterGrantAuditStore.provision(p,id(1),true);
            try{HunterGrantAuditStore.open(p,id(201),true);throw new AssertionError("foreign deployment");}
            catch(IOException expected){need(true);}
            try{HunterGrantAuditStore.open(p,id(1),false);throw new AssertionError("unapproved POSIX");}
            catch(IOException expected){need(true);}
            var a=HunterGrantAuditStore.open(p,id(1),true);
            need(a.inspect(one)==Status.NO_RECORD&&a.retire(one)==Change.REFUSED);
            need(a.record(one)==Change.DURABLE&&a.inspect(one)==Status.PROPOSED_BLOCKED);
            final byte[] proposed=Files.readAllBytes(p.resolve("proposed-"+one.request()));
            need(a.record(one)==Change.ALREADY_PRESENT);
            var re=HunterGrantAuditStore.open(p,id(1),true);
            need(re.inspect(one)==Status.PROPOSED_BLOCKED&&restart("blocked",p));
            var reboot=row(12,13,8,9,1,301);
            need(re.inspect(reboot)==Status.REFUSED&&re.record(reboot)==Change.REFUSED&&re.retire(reboot)==Change.REFUSED);
            var replacedEncounter=row(2,3,18,9,100,400);
            need(re.inspect(replacedEncounter)==Status.REFUSED&&re.record(replacedEncounter)==Change.REFUSED
                &&re.retire(replacedEncounter)==Change.REFUSED);
            need(re.retire(one)==Change.DURABLE&&re.retire(one)==Change.ALREADY_PRESENT);
            re=HunterGrantAuditStore.open(p,id(1),true);
            need(re.inspect(one)==Status.RETIRED&&re.record(one)==Change.REFUSED&&restart("retired",p));
            need(java.util.Arrays.equals(proposed,Files.readAllBytes(p.resolve("proposed-"+one.request()))));
            var fresh=row(12,13,18,19,1,301);
            need(re.record(fresh)==Change.DURABLE&&re.inspect(fresh)==Status.PROPOSED_BLOCKED);
            need(re.inspect(one)==Status.RETIRED);
            var torn=row(12,13,28,29,1,301);
            var tornPath=p.resolve("proposed-"+torn.request());
            Files.createFile(tornPath,PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rw-------")));
            need(re.inspect(torn)==Status.REFUSED&&re.record(torn)==Change.REFUSED&&Files.size(tornPath)==0);
            var linked=row(12,13,38,39,1,301);
            Files.createSymbolicLink(p.resolve("proposed-"+linked.request()),p.resolve("proposed-"+fresh.request()).getFileName());
            need(re.inspect(linked)==Status.REFUSED&&re.record(linked)==Change.REFUSED);
            Files.setPosixFilePermissions(p.resolve("proposed-"+fresh.request()),PosixFilePermissions.fromString("rw-r--r--"));
            need(re.inspect(fresh)==Status.REFUSED&&re.retire(fresh)==Change.REFUSED);
            Files.move(p,top.resolve("other"));
            HunterGrantAuditStore.provision(p,id(1),true);
            need(re.inspect(one)==Status.REFUSED&&re.record(one)==Change.REFUSED);
        }finally{
            try(var walk=Files.walk(top)){
                for(var file:walk.sorted(Comparator.reverseOrder()).toList())Files.deleteIfExists(file);
            }
        }
        System.out.println(n+" Hunter private durable proposal/reopen/refusal assertions passed");
    }
    private static boolean restart(String action,Path path)throws IOException,InterruptedException{
        var child=new ProcessBuilder(Path.of(System.getProperty("java.home"),"bin","java").toString(),
            "-ea","-cp",System.getProperty("java.class.path"),HunterGrantAuditStoreTest.class.getName(),action,
            path.toAbsolutePath().toString()).inheritIO().start();
        if(!child.waitFor(15,java.util.concurrent.TimeUnit.SECONDS)){
            child.destroyForcibly();
            throw new AssertionError("isolated audit restart stalled");
        }
        return child.exitValue()==0;
    }
}
