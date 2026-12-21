package origins.population.signed;

import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.attribute.PosixFilePermissions;
import java.util.Comparator;
import java.util.Optional;
import java.util.UUID;
import origins.nativeproof.WildDropEndObserver;
import origins.population.signed.SignedPopulationDefeatEligibility.Scope;

/** Negative native observer opening against a real durable scratch ticket and
 * an isolated classloader with no game classes. No fabricated event. */
public final class SignedPopulationObserverPreflightTest {
    static final UUID DEPLOY=new UUID(1,1),WORLD=new UUID(1,2),ENTITY=new UUID(1,3),MON=new UUID(1,4);
    static void require(boolean a){if(!a)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        Path root=Files.createTempDirectory("origins-closed-observer-",PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rwx------")));
        try{
            Path journal=root.resolve("icewash");
            var key=new SignedPopulationJournal.Key(DEPLOY,WORLD,SignedPopulationSite.ICEWASH_F008);
            var original=new SignedPopulationJournal.Original(50L,ENTITY,MON);
            SignedPopulationIdentityFence.provision(journal,key,true);
            SignedPopulationJournal.provision(journal,key,true);
            var fleet=SignedPopulationIdentityFence.scope(journal,key);
            try(var j=SignedPopulationJournal.open(journal,key,true)){require(j.reserve(original));}
            try(var f=SignedPopulationIdentityFence.open(fleet)){require(f.burn(SignedPopulationSite.ICEWASH_F008,original));}
            try(var j=SignedPopulationJournal.open(journal,key,true)){require(j.bind(original));}
            var claim=new SignedPopulationBoundDefeat.Claim(DEPLOY,WORLD,ENTITY,MON,new UUID(1,5),new UUID(1,6),new UUID(1,7),50);
            try(var ticket=SignedPopulationBoundDefeat.consumePrivate(journal,claim,true,true)){
                var host=new WildDropEndObserver.Host(){
                    public boolean privateSandbox(){return true;}
                    public boolean serverThread(){return true;}
                    public Scope approvedDefeatScope(){return new Scope(DEPLOY,WORLD,fleet.canonicalFile());}
                    public Optional<WildDropEndObserver.ManagedBinding> current(Object p,Object e,UUID specimen,UUID who,UUID battle){
                        throw new AssertionError("no native lookup in preflight");
                    }
                    public void observed(WildDropEndObserver.Observation exact){throw new AssertionError("no ordinary receipt");}
                    public void observedSigned(WildDropEndObserver.SignedObservation exact){throw new AssertionError("no signed receipt");}
                };
                try(var noNative=new java.net.URLClassLoader(new java.net.URL[0],ClassLoader.getPlatformClassLoader())){
                    for(int i=0;i<2;i++){
                        try(var observer=WildDropEndObserver.openSignedPrivate(host,noNative,ticket)){
                            throw new AssertionError("native observer opened without release "+observer);
                        }catch(ClassNotFoundException expected){/* exact negative release preflight */}
                    }
                }
                require(ticket.armOnce()); // no preflight may consume the surviving one-shot arm.
                require(!ticket.armOnce());
            }
        }finally{
            try(var paths=Files.walk(root)){for(var p:paths.sorted(Comparator.reverseOrder()).toList())Files.delete(p);}
        }
        System.out.println("Real scratch bound proof survives two missing-release preflights; no native subscription or defeat");
    }
}
