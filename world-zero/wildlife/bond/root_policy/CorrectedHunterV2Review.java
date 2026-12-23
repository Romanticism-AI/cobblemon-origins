package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
/** Separate numeric candidate pin, not the canonical prior user design.
 * No runtime approval or key is conferred by this static review. */
final class CorrectedHunterV2Review {
 static final String PIN="c9fe4605b9a1075d671774d8e32ba3843432ae2a507b4c33e84060925393d61e";
 static boolean exact(Path file)throws IOException{return file!=null&&PIN.equals(RootBondPolicy.digest(file));}
 private CorrectedHunterV2Review(){}
}
