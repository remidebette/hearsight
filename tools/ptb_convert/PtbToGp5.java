import java.io.*;

/** A Power Tab file (.ptb) -> Guitar Pro 5, through TuxGuitar's own reader and writer (by reflection: its classes
 *  are built for Java 21, this file for 17). Usage: java -cp <tuxguitar jars>;. PtbToGp5 in.ptb out.gp5 */
public class PtbToGp5 {
    static Class<?> c(String n) throws Exception { return Class.forName(n); }

    public static void main(String[] a) throws Exception {
        Class<?> fac = c("app.tuxguitar.song.factory.TGFactory"), ctx = c("app.tuxguitar.io.base.TGSongStreamContext");
        Object factory = fac.getConstructor().newInstance();
        Class<?> rh = c("app.tuxguitar.io.base.TGSongReaderHandle");
        Object r = rh.getConstructor().newInstance();
        rh.getMethod("setFactory", fac).invoke(r, factory);
        rh.getMethod("setContext", ctx).invoke(r, ctx.getConstructor().newInstance());
        rh.getMethod("setInputStream", InputStream.class).invoke(r, new BufferedInputStream(new FileInputStream(a[0])));
        Object in = c("app.tuxguitar.io.ptb.PTInputStream").getConstructor().newInstance();
        in.getClass().getMethod("read", rh).invoke(in, r);
        Object song = rh.getMethod("getSong").invoke(r);

        Class<?> gs = c("app.tuxguitar.io.gtp.GTPSettings"), wh = c("app.tuxguitar.io.base.TGSongWriterHandle");
        Object out = c("app.tuxguitar.io.gtp.GP5OutputStream").getConstructor(gs).newInstance(gs.getConstructor().newInstance());
        Object w = wh.getConstructor().newInstance();
        wh.getMethod("setFactory", fac).invoke(w, factory);
        wh.getMethod("setContext", ctx).invoke(w, ctx.getConstructor().newInstance());
        wh.getMethod("setSong", c("app.tuxguitar.song.models.TGSong")).invoke(w, song);
        try (OutputStream os = new BufferedOutputStream(new FileOutputStream(a[1]))) {
            wh.getMethod("setOutputStream", OutputStream.class).invoke(w, os);
            out.getClass().getMethod("write", wh).invoke(out, w);
        }
        System.out.println("wrote " + a[1]);
    }
}
