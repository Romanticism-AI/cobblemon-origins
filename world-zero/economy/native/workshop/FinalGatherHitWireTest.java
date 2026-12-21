package origins.workshop;
import java.util.UUID;
import java.nio.file.*;
final class FinalGatherHitWireTest{
 public static void main(String[] args)throws Exception{if(args.length!=2)throw new AssertionError("paths");UUID owner=new UUID(0,1),world=new UUID(0,2),session=new UUID(0,3),marker=new UUID(0,4),serial=new UUID(0,5);var a=NativeGatherCallback.Site.KETTLE;var b=NativeStormfernObserver.Site.WINDFOLD_BANK;var h1=new NativeFinalGatherObserver.Hit(NativeFinalGatherObserver.event(owner,marker,a,100),owner,world,session,FinalPhysicalStageScope.GEOMETRY,a.key,a.key,marker,serial,100,a.source,1,0);var h2=new NativeStormfernObserver.Hit(NativeStormfernObserver.event(owner,marker,b,110),owner,world,session,FinalPhysicalStageScope.GEOMETRY,b.alias,b.pool,marker,serial,110,b.source,b.origin,7);Files.write(Path.of(args[0]),FinalGatherHitWire.encode(h1),StandardOpenOption.CREATE_NEW);Files.write(Path.of(args[1]),FinalGatherHitWire.encode(h2),StandardOpenOption.CREATE_NEW);System.out.println("PASS detached final six/native Stormfern alias hit envelopes, no mounted receiver");}
}
