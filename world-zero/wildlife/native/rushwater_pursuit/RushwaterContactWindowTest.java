package origins.rushwater.pursuit;

final class RushwaterContactWindowTest {
    private static int passed;
    private static void need(boolean yes){if(!yes)throw new AssertionError("case "+(passed+1));passed++;}
    public static void main(String[] args){
        need(RushwaterContactWindow.core(933.5,70,569.5));
        need(!RushwaterContactWindow.core(925.5,70,571.5));
        need(!RushwaterContactWindow.core(928.5,70,569.5));
        need(!RushwaterContactWindow.core(934.5,70,568.9));
        need(!RushwaterContactWindow.core(934.5,70,571.1));
        need(!RushwaterContactWindow.core(934.5,70.12,569.5));
        need(!RushwaterContactWindow.core(Double.POSITIVE_INFINITY,70,569.5));
        need(RushwaterContactWindow.range(1,0));need(!RushwaterContactWindow.range(.75,0));
        need(!RushwaterContactWindow.range(1,1));need(!RushwaterContactWindow.range(Double.NaN,0));
        var contact=new RushwaterContactWindow();
        need(!contact.consume(-1,true,0));
        for(int i=0;i<7;i++)need(!contact.consume(i,true,0));
        need(!contact.consume(6,true,0));
        need(!contact.consume(5,true,0));
        need(contact.consume(7,true,0));
        need(!contact.consume(7,true,0));
        for(int i=8;i<67;i++)need(!contact.consume(i,true,67));
        for(int i=67;i<74;i++)need(!contact.consume(i,true,67));
        need(contact.consume(74,true,67));
        for(int i=75;i<184;i++)need(!contact.consume(i,true,134));
        var interrupted=new RushwaterContactWindow();
        for(int i=0;i<7;i++)need(!interrupted.consume(i,true,0));
        need(!interrupted.consume(7,false,0));
        for(int i=8;i<15;i++)need(!interrupted.consume(i,true,0));
        need(!interrupted.consume(16,true,0));
        for(int i=17;i<23;i++)need(!interrupted.consume(i,true,0));
        need(interrupted.consume(23,true,0));
        need(!interrupted.consume(Integer.MAX_VALUE,true,0));
        need(RushwaterNativeMelee.arm(false,null,null,null,null,null)==null);
        need(RushwaterNativeMelee.arm(true,null,null,null,null,null)==null);
        need(RushwaterNativeMelee.armCurrent(true,null,null,null,null,null)==null);
        var host=(RushwaterNativeMelee.PrivateHost)(a,b,c,d,e)->null;
        need(!host.approvedCurrentMap(null,null,null,null,null,0));
        need(RushwaterNativeMelee.mapPins(true,"02c5871b97f3ed2107f1b5fc9e4115e2f94f210614da975a702d91e8277920b7","276c7e039bb76a6d43912e0b763a7049880fb72bafacb878a3f1236044905318"));
        need(!RushwaterNativeMelee.mapPins(false,"02c5871b97f3ed2107f1b5fc9e4115e2f94f210614da975a702d91e8277920b7","276c7e039bb76a6d43912e0b763a7049880fb72bafacb878a3f1236044905318"));
        need(!RushwaterNativeMelee.mapPins(true,"7d97418dc9b03260279063aeb79fc2275567670792404ec4151fa73f9cfeca95","e8b9614f9714a8f75a8277af67d76d8c9942c3bff6c72a2141bb69b24bd7c5fd"));
        String commercial="31dbad4ed5bfd9f01ccc409dd5007daa5de333a2185319f3c26e9dcf1cbd63f9";
        String current="02c5871b97f3ed2107f1b5fc9e4115e2f94f210614da975a702d91e8277920b7";
        String region="276c7e039bb76a6d43912e0b763a7049880fb72bafacb878a3f1236044905318";
        need(RushwaterNativeMelee.mapPins(false,true,commercial,region));
        need(!RushwaterNativeMelee.mapPins(true,true,commercial,region));
        need(!RushwaterNativeMelee.mapPins(false,true,current,region));
        need(!RushwaterNativeMelee.mapPins(true,false,commercial,region));
        need(RushwaterNativeMelee.armCommercial(true,null,null,null,null,null)==null);
        need(!((RushwaterNativeMelee.PrivateHost)(a,b,c,d,e)->null).approvedCommercialMap(null,null,null,null,null,0));
        System.out.println(passed+" contact bounds, interrupted or replayed tick, cooldown, ceiling and typed refusal assertions passed");
    }
}
