package origins.qa;

import java.nio.file.Files;
import java.nio.file.Path;
import java.lang.reflect.InvocationTargetException;
import java.util.List;

/** Actual Mojang 1.21.1 client model deserialization, no window or rendering. */
public final class VanillaItemModelAudit {
    private static void need(boolean ok,String why){if(!ok)throw new IllegalStateException(why);}
    public static void main(String[] args)throws Exception {
        var type=Class.forName("ggb");
        var parse=type.getMethod("a",String.class);
        var elements=type.getMethod("a");
        var raw=Files.readString(Path.of(args[0]));
        Object model=parse.invoke(null,raw);
        need(((List<?>)elements.invoke(model)).size()==Integer.parseInt(args[1]),"unexpected parsed model size");
        // The official parser should reject unsupported rotation and coordinate
        // ranges in isolated adversarial fixtures, not just accept this input.
        String badAngle="{\"elements\":[{\"from\":[0,0,0],\"to\":[2,2,2],\"rotation\":{\"origin\":[1,1,1],\"axis\":\"z\",\"angle\":30},\"faces\":{\"north\":{\"texture\":\"#x\"}}}]}";
        String badExtent="{\"elements\":[{\"from\":[-17,0,0],\"to\":[2,2,2],\"faces\":{\"north\":{\"texture\":\"#x\"}}}]}";
        for(String bad:List.of(badAngle,badExtent)){
            try{parse.invoke(null,bad);throw new IllegalStateException("native parser accepted invalid element");}
            catch(InvocationTargetException rejected){need(rejected.getCause() instanceof com.google.gson.JsonParseException,"unexpected parser failure");}
        }
        System.out.println("Official 1.21.1 client model parser: "+args[1]+" elements, angle and extent negatives; no GPU or client opened");
    }
}
