package nekomc.cinema;

import org.cef.browser.*;
import org.cef.handler.CefRenderHandler;
import java.net.URI;
import java.util.Objects;
import java.util.function.Consumer;

/** Compile-checked JCEF 152 adapter. No native initialization, no web/media fetch, no frame export. */
public final class CefFrameBridge implements AutoCloseable {
    private final CefBrowser browser;
    private final CefRenderHandler handler;
    private final Consumer<CefPaintEvent> listener;
    private final FrameMailbox mailbox;
    private final String packagedPage;
    public CefFrameBridge(CefBrowser browser,FrameMailbox mailbox,String exactLoopbackPage){
        this.browser=Objects.requireNonNull(browser);this.mailbox=Objects.requireNonNull(mailbox);
        URI u=URI.create(exactLoopbackPage);
        if(!"http".equals(u.getScheme())||!"127.0.0.1".equals(u.getHost())||u.getPort()<1||u.getRawUserInfo()!=null||
           !"/".equals(u.getRawPath())||u.getRawQuery()!=null||u.getRawFragment()!=null)throw new IllegalArgumentException("exact local packaged page required");
        this.packagedPage=u.toString();
        this.handler=Objects.requireNonNull(browser.getRenderHandler(),"windowless rendering required");
        this.listener=e->{if(!e.getPopup()&&e.getBrowser()==browser)mailbox.offer(e.getRenderedFrame(),e.getWidth(),e.getHeight(),System.nanoTime());};
        // API exists in upstream cef-api 152.0.6. Browser remains an explicit owned local instance.
        handler.addOnPaintListener(listener);
        browser.setWindowlessFrameRate(15);
    }
    /** Applies state only to our exact top-level packaged page. Must be called after its onLoadEnd. */
    public boolean apply(CinemaSnapshot s){
        CefFrame f=browser.getMainFrame();
        if(f==null||!f.isMain()||!f.isValid()||!packagedPage.equals(f.getURL()))return false;
        f.executeJavaScript(s.pageScript(),packagedPage,0);return true;
    }
    @Override public void close(){handler.removeOnPaintListener(listener);mailbox.close();}
}
