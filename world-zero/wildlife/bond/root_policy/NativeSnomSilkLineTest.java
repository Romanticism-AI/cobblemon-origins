package origins.partybond.root;

import java.nio.file.Path;
import static origins.partybond.root.SnomSilkLine.*;
import static origins.partybond.root.PidgeyKeenEye.V;

final class NativeSnomSilkLineTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var off=NativeSnomSilkLine.candidateOnly(false,null,null,null,null,null,null,null,null);
        ok(off.invoke(new Object(),0,Step.AIM).status()==Status.OFF);
        ok(off.invoke(new Object(),0,Step.CROSS).status()==Status.OFF);
        try{NativeSnomSilkLine.candidateOnly(true,null,null,null,null,null,null,Path.of("root"),Path.of("catalog"));throw new AssertionError();}
        catch(java.io.IOException expected){}
        var b=NativeSnomSilkLine.lane(new Pair(new V(0,1,0),new V(3,1,4)));
        ok(b!=null&&b.field_1323==-.5&&b.field_1320==3.5&&b.field_1321==-.5&&b.field_1324==4.5&&b.field_1322==1&&b.field_1325==1.1);
        ok(NativeSnomSilkLine.lane(new Pair(new V(0,1,0),new V(3,1,4.01)))==null);
        ok(NativeSnomSilkLine.lane(new Pair(new V(0,1,0),new V(1,2,0)))==null);
        ok(NativeSnomSilkLine.lane(new Pair(new V(0,1,0),new V(0,1,0)))==null);
        System.out.println("PASS typed native F023 OFF, closed absent authority, exact maximum five-block radius-half corridor bounds");
    }
}
