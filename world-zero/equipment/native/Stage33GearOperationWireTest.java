package origins.equipment;
import java.security.MessageDigest;
import java.util.*;
final class Stage33GearOperationWireTest{
    private static UUID id(int n){return new UUID(0,n);}
    public static void main(String[] args)throws Exception{
        var scope=new Stage33GearOperationReceipt.Scope(id(1),id(2),id(3),id(4),id(6),Stage33GearOperationReceipt.STAGE,Stage33GearOperationReceipt.GEOMETRY);
        var move=new Stage33GearOperationReceipt.Move("RING_1",10,0,true,id(5),1,1,(1L<<33)+5,"a".repeat(64),"b".repeat(64));
        var m=new Stage33GearOperationReceipt.Mark(scope,move);
        var raw=Stage33GearOperationWire.committedFixture(m,"c".repeat(64),move.tick());
        String h=HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(raw));
        System.out.println("Stage33 gear native canonical SHA "+h);
        try{Stage33GearOperationWire.payload(null);throw new AssertionError("fabricated native proof");}catch(IllegalArgumentException expected){}
    }
}
