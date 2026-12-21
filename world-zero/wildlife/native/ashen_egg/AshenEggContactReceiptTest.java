package origins.nativeproof.ashenegg;

import java.util.*;
import java.nio.charset.StandardCharsets;

final class AshenEggContactReceiptTest {
    static UUID u(long n){return new UUID(0,n);}
    public static void main(String[] args)throws Exception{
        long base=1L<<33;
        var v=new AshenEggWitness.Victory(u(90),"1".repeat(32),u(11),u(13),u(91),
            List.of(u(1),u(2)),100,101,base+14,base+100);
        var witness=new AshenEggWitness(v);
        byte[] key=new byte[32];Arrays.fill(key,(byte)'E');
        for(int role=1;role<=2;role++){
            var sample=witness.inspect(new AshenEggWitness.Seen(v,u(role),base+14+role,
                AshenEggWitness.PADS.get(role-1),AshenEggWitness.DAIS,AshenEggWitness.DAIS,
                true,true,true,true,true,true,true)).orElseThrow();
            var signed=AshenEggContactReceipt.sign(sample,15+role,key);
            String expected=role==1?"ba0caafda993e463ae8309932a0f2d489e1389ba80cbb4adad97b1a2664565a5":
                "d3a65b05c0ec4f62fb9b7d097bd91bc52683faef3c4b618c2617e399974b6332";
            if(!signed.mac().equals(expected))throw new AssertionError("canonical contact vector changed");
            System.out.println(new String(signed.payload(),StandardCharsets.US_ASCII));
            System.out.println(signed.mac());
            try{
                AshenEggContactReceipt.sign(new AshenEggWitness.Sample(v,u(3),role,
                    sample.observedWorldTick(),sample.feet(),sample.hit()),15+role,key);
                throw new AssertionError("foreign contact");
            }catch(IllegalArgumentException refused){}
        }
    }
}
