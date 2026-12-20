package origins.partybond.root;

import java.io.IOException;

final class NativeHunterGrantCaptureClosedTest {
    public static void main(String[] args)throws IOException {
        if(NativeHunterGrantCapture.candidateOnly(false,null,null,null,null)!=null)
            throw new AssertionError("disabled capture must stay absent");
        try{
            NativeHunterGrantCapture.candidateOnly(true,null,null,null,null);
            throw new AssertionError("unprovisioned encounter opened");
        }catch(IOException expected){/* no native startup */}
        System.out.println("typed Hunter durable proposal OFF and missing native eligibility/encounter refused");
    }
}
