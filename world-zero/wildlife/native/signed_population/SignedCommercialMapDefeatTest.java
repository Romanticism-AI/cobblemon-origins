package origins.population.signed;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.attribute.PosixFilePermissions;
import java.util.Comparator;
import java.util.Optional;
import java.util.UUID;
import origins.nativeproof.WildDropEndObserver;
import origins.population.signed.SignedPopulationDefeatEligibility.Scope;

public final class SignedCommercialMapDefeatTest {
    private static int n;
    private static void require(boolean a){n++;if(!a)throw new AssertionError("case "+n);}
    public static void main(String[] args)throws Exception{
        var root=Files.createTempDirectory("origins-current-map-defeat-",PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rwx------")));
        try{
            var p=root.resolve("site");
            var deploy=new UUID(1,1);var world=new UUID(1,2);
            var o=new SignedPopulationJournal.Original(50,new UUID(1,3),new UUID(1,4));
            var key=new SignedPopulationJournal.Key(deploy,world,SignedPopulationSite.ICEWASH_F008,false,false,false,true);
            var claim=new SignedPopulationBoundDefeat.Claim(deploy,world,o.entity(),o.pokemon(),
                new UUID(1,5),new UUID(1,6),new UUID(1,7),50);
            SignedPopulationIdentityFence.provision(p,key,true);SignedPopulationJournal.provision(p,key,true);
            var fleet=SignedPopulationIdentityFence.scope(p,key);
            try(var j=SignedPopulationJournal.open(p,key,true)){require(j.reserve(o));}
            try(var f=SignedPopulationIdentityFence.open(fleet)){require(f.burn(key.site(),o));}
            try(var j=SignedPopulationJournal.open(p,key,true)){require(j.bind(o));}
            try(var held=CommercialBoundSpecimen.openReviewed(p,deploy,world,"F008",true,true,true,true)){
                require(held.matches(deploy,world,"F008",o.entity(),o.pokemon(),SignedPopulationCommercialMap.ARCHIVE,
                    SignedPopulationCommercialMap.localPin(SignedPopulationSite.ICEWASH_F008).split(" ",-1)[0],50));
            }
            try(var held=IcewashBoundSpecimen.openReviewedCommercialMap(p,deploy,world,true,true,true,true)){
                require(held.commercialMap()&&!held.laterMap()&&held.boundSavedTick()==50);
                require(held.matches(deploy,world,o.entity(),o.pokemon(),50));
                require(!held.matches(deploy,world,o.entity(),o.pokemon(),49));
            }
            try(var nope=IcewashBoundSpecimen.openReviewedLaterMap(p,deploy,world,true,true,true)){
                throw new AssertionError("V2 not current holder "+nope);
            }catch(IOException expected){n++;}
            try(var nope=IcewashBoundSpecimen.openReviewedCommercialMap(p,deploy,world,true,true,false,true)){
                throw new AssertionError("missing current map approval "+nope);
            }catch(IOException expected){n++;}
            try(var nope=IcewashBoundSpecimen.openReviewedCommercialMap(p,deploy,world,true,true,true,false)){
                throw new AssertionError("missing current site approval "+nope);
            }catch(IOException expected){n++;}
            try(var nope=IcewashBoundSpecimen.openPrivate(p,deploy,world,true,true)){
                throw new AssertionError("old holder "+nope);
            }catch(IOException expected){n++;}
            try(var nope=SignedPopulationBoundDefeat.consumePrivate(p,claim,true,true)){
                throw new AssertionError("old proof "+nope);
            }catch(IOException expected){n++;}
            try(var nope=SignedPopulationBoundDefeat.consumeReviewedCommercialMapScratch(p,claim,true,true,false,true)){
                throw new AssertionError("unapproved "+nope);
            }catch(IOException expected){n++;}
            try(var nope=SignedPopulationBoundDefeat.consumeReviewedLaterMap(p,claim,true,true,true)){
                throw new AssertionError("V2 not current "+nope);
            }catch(IOException expected){n++;}
            try(var nope=SignedPopulationBoundDefeat.consumeReviewedCommercialMapScratch(p,claim,true,true,true,false)){
                throw new AssertionError("site approval missing "+nope);
            }catch(IOException expected){n++;}
            try(var nope=SignedPopulationBoundDefeat.consumeReviewedCommercialMapFromStart(p,null,true,true,true,true)){
                throw new AssertionError("missing opaque actual native start "+nope);
            }catch(IOException expected){n++;}
            var fixed=root.resolve("origins-split-ice-wash-f008-defeat-consumed.v1");
            require(!Files.exists(fixed));
            try(var nope=SignedPopulationBoundDefeat.consumeReviewedCurrentMap(p,claim,true,true,true,true)){
                throw new AssertionError("V4 producer accepted V5 journal "+nope);
            }catch(IOException expected){n++;}
            try(var t=SignedPopulationBoundDefeat.consumeReviewedCommercialMapScratch(p,claim,true,true,true,true)){
                require(t.commercialMap()&&!t.currentMap()&&!t.laterMap()&&!t.nativeStartBound()&&t.composedArchive().equals(SignedPopulationCommercialMap.ARCHIVE));
                var bytes=Files.readAllBytes(fixed);
                require(new String(bytes,java.nio.charset.StandardCharsets.US_ASCII).startsWith("ORIGINS-SIGNED-DEFEAT-CONSUMED-V5 "));
                require(new String(bytes,java.nio.charset.StandardCharsets.US_ASCII).contains(t.composedArchive()+" "+t.composedLocalPin()));
                require(t.consumptionSerial().equals("5c1ae319a50709995113f122bb47bd4d8efe7a0bc47396eb374574d5f946483b"));
                require(t.consumptionSerial().equals(java.util.HexFormat.of().formatHex(java.security.MessageDigest.getInstance("SHA-256").digest(bytes))));
                var h=new WildDropEndObserver.Host(){
                    public boolean privateSandbox(){return true;}
                    public boolean serverThread(){return true;}
                    public Scope approvedDefeatScope(){return new Scope(deploy,world,fleet.canonicalFile());}
                    public Optional<WildDropEndObserver.ManagedBinding> current(Object p,Object e,UUID mon,UUID account,UUID battle){throw new AssertionError("native unavailable");}
                    public void observed(WildDropEndObserver.Observation event){throw new AssertionError("not native");}
                };
                try(var loader=new java.net.URLClassLoader(new java.net.URL[0],ClassLoader.getPlatformClassLoader())){
                    try(var nope=WildDropEndObserver.openSignedPrivate(h,loader,t)){
                        throw new AssertionError("legacy arm "+nope);
                    }catch(IllegalStateException expected){n++;}
                    try(var nope=WildDropEndObserver.openSignedLaterMapPrivate(h,loader,t)){
                        throw new AssertionError("old composed map "+nope);
                    }catch(IllegalStateException expected){n++;}
                    try(var nope=WildDropEndObserver.openSignedCommercialMapPrivate(h,loader,t)){
                        throw new AssertionError("unapproved current native map "+nope);
                    }catch(IllegalStateException expected){n++;}
                }
                // Even a host claiming current map approval cannot make a
                // raw scratch Claim become a real accepted native start.
                var claimingHost=new WildDropEndObserver.Host(){
                    public boolean privateSandbox(){return true;}
                    public boolean serverThread(){return true;}
                    public Scope approvedDefeatScope(){return new Scope(deploy,world,fleet.canonicalFile());}
                    public boolean approvedCommercialMap(SignedPopulationBoundDefeat.Claim c,String a,String p){return true;}
                    public Optional<WildDropEndObserver.ManagedBinding> current(Object p,Object e,UUID mon,UUID account,UUID battle){throw new AssertionError("native unavailable");}
                    public void observed(WildDropEndObserver.Observation event){throw new AssertionError("not native");}
                };
                try(var loader=new java.net.URLClassLoader(new java.net.URL[0],ClassLoader.getPlatformClassLoader())){
                    try(var nope=WildDropEndObserver.openSignedCommercialMapPrivate(claimingHost,loader,t)){
                        throw new AssertionError("scratch Claim became native admission "+nope);
                    }catch(IllegalStateException expected){n++;}
                }
                require(!t.commercialNativeBattleMatches(new Object()));
                require(!t.commercialNativeBattleMatches(null));
                try(var nope=WildDropEndObserver.openSignedCurrentMapPrivate(claimingHost,null,t)){
                    throw new AssertionError("V5 scratch accepted by V4 "+nope);
                }catch(IllegalStateException expected){n++;}
                require(t.armOnce()); // negative native checks never spent arm
                require(t.matches(o.entity(),o.pokemon(),claim.encounter(),claim.participant(),claim.battle(),"cobblemon:bergmite"));
                require(!t.matches(o.entity(),o.pokemon(),claim.encounter(),claim.participant(),claim.battle(),"cobblemon:swinub"));
                require(t.issueOnce()&&!t.issueOnce());
            }
            try(var nope=SignedPopulationBoundDefeat.consumeReviewedCommercialMapScratch(p,claim,true,true,true,true)){
                throw new AssertionError("consumed twice "+nope);
            }catch(IOException expected){n++;}
        }finally{
            try(var paths=Files.walk(root)){for(var p:paths.sorted(Comparator.reverseOrder()).toList())Files.delete(p);}
        }
        System.out.println(n+" commercial V5 map actual scratch consumed-marker, default native refusal and no replay cases passed");
    }
}
