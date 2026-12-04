import UIKit
import Capacitor

class SceneDelegate: UIResponder, UIWindowSceneDelegate {
    var window: UIWindow?

    func scene(_ scene: UIScene, willConnectTo session: UISceneSession, options connectionOptions: UIScene.ConnectionOptions) {
        guard let windowScene = scene as? UIWindowScene else { return }

        window = UIWindow(windowScene: windowScene)
        window?.rootViewController = RafiqViewController()
        window?.makeKeyAndVisible()

        SceneDelegateProxy.shared.scene(scene, willConnectTo: session, options: connectionOptions)
    }

    func scene(_ scene: UIScene, openURLContexts URLContexts: Set<UIOpenURLContext>) {
        SceneDelegateProxy.shared.scene(scene, openURLContexts: URLContexts)
    }

    func scene(_ scene: UIScene, continue userActivity: NSUserActivity) {
        SceneDelegateProxy.shared.scene(scene, continue: userActivity)
    }
}

/// The app's own screen colour behind the web pages: cream, or the dark paper colour when the phone is in dark mode.
/// Between two pages the web view shows this colour, so it matches the pages and nothing flashes.
class RafiqViewController: CAPBridgeViewController {
    private let paper = UIColor { $0.userInterfaceStyle == .dark
        ? UIColor(red: 0x1B / 255, green: 0x18 / 255, blue: 0x15 / 255, alpha: 1)
        : UIColor(red: 0xF1 / 255, green: 0xEC / 255, blue: 0xE0 / 255, alpha: 1) }

    private func paint() {
        view.backgroundColor = paper
        guard let web = webView else { return }
        web.isOpaque = true
        web.backgroundColor = paper
        web.scrollView.backgroundColor = paper
        if #available(iOS 15.0, *) { web.underPageBackgroundColor = paper }
    }
    override func viewDidLoad() { super.viewDidLoad(); paint() }
    override func viewWillAppear(_ animated: Bool) { super.viewWillAppear(animated); paint() }
    override func viewDidAppear(_ animated: Bool) { super.viewDidAppear(animated); paint() }
}
