import Foundation
import UIKit
import StoreKit
import Capacitor
#if canImport(AppTrackingTransparency)
import AppTrackingTransparency
#endif
#if canImport(GoogleMobileAds)
import GoogleMobileAds
#endif
#if canImport(UserMessagingPlatform)
import UserMessagingPlatform
#endif

/**
 * 게임(HTML) <-> iOS 연결.
 * Android AppBridgePlugin.java 와 동일한 JS 계약:
 *  - showRewarded()         -> { rewarded: Bool }
 *  - purchase({productId})  -> { purchases: [ {state, products, token, acknowledged, orderId} ] }
 *  - queryPurchases()       -> { purchases: [...] }
 *  - restorePurchases()     -> { purchases: [...], restored: [String] }
 *  - consume({token})       -> resolve()
 *  - acknowledge({token})   -> resolve()
 *  - openUrl({url})         -> resolve()
 */
@objc(AppBridgePlugin)
public class AppBridgePlugin: CAPPlugin, CAPBridgedPlugin {
    public let identifier = "AppBridgePlugin"
    public let jsName = "AppBridge"
    public let pluginMethods: [CAPPluginMethod] = [
        CAPPluginMethod(name: "showRewarded", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "purchase", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "queryPurchases", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "restorePurchases", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "consume", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "acknowledge", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "openUrl", returnType: CAPPluginReturnPromise)
    ]

    // Codemagic 빌드 시 Info.plist의 ADMOB_REWARDED_UNIT_ID에 실제 iOS AdMob 광고 단위 ID를 주입함.
    // 로컬/시뮬레이터 디버그 빌드에서는 Google 공식 iOS 보상형 테스트 ID로 폴백.
    private static let testRewardedUnitId = "ca-app-pub-3940256099942544/1712485313"
    private static var rewardedUnitId: String {
        if let v = Bundle.main.object(forInfoDictionaryKey: "ADMOB_REWARDED_UNIT_ID") as? String {
            let trimmed = v.trimmingCharacters(in: .whitespacesAndNewlines)
            if !trimmed.isEmpty { return trimmed }
        }
        return testRewardedUnitId
    }

    private static let allowedUrlPrefix = "https://880220s-beep.github.io/"
    private static let allProductIds: Set<String> = ["noads", "dia150", "dia500", "dia1200"]

    private var txUpdatesTask: Task<Void, Never>?

    #if canImport(GoogleMobileAds)
    private var rewardedAd: RewardedAd?
    private var adLoading = false
    private var adShowing = false
    private var adsInitStarted = false
    private var adsReady = false
    private var activeAdCall: CAPPluginCall?
    private var activeAdEarnedReward = false
    #endif

    override public func load() {
        startTransactionListener()
        gatherConsentThenInitAds()
    }

    deinit {
        txUpdatesTask?.cancel()
    }

    // MARK: - StoreKit 2 Transaction Updates Listener
    private func startTransactionListener() {
        txUpdatesTask?.cancel()
        txUpdatesTask = Task.detached(priority: .background) {
            for await result in Transaction.updates {
                if case .verified(let tx) = result {
                    await tx.finish()
                }
            }
        }
    }

    // MARK: - Consent (UMP) + AdMob Init
    private func gatherConsentThenInitAds() {
        #if canImport(GoogleMobileAds)
        #if canImport(UserMessagingPlatform)
        DispatchQueue.main.async { [weak self] in
            guard let self = self else { return }
            let params = RequestParameters()
            ConsentInformation.shared.requestConsentInfoUpdate(with: params) { [weak self] error in
                guard let self = self else { return }
                if error != nil {
                    if ConsentInformation.shared.canRequestAds {
                        self.initAdsOnce()
                    }
                    return
                }
                let presenter = self.bridge?.viewController
                ConsentForm.loadAndPresentIfRequired(from: presenter) { [weak self] _ in
                    guard let self = self else { return }
                    if ConsentInformation.shared.canRequestAds {
                        self.initAdsOnce()
                    }
                }
            }
            if ConsentInformation.shared.canRequestAds {
                self.initAdsOnce()
            }
        }
        #else
        initAdsOnce()
        #endif
        #endif
    }

    private func initAdsOnce() {
        #if canImport(GoogleMobileAds)
        DispatchQueue.main.async { [weak self] in
            guard let self = self, !self.adsInitStarted else { return }
            self.adsInitStarted = true
            self.adsReady = true
            MobileAds.shared.start { [weak self] _ in
                self?.loadRewardedAd()
            }
        }
        #endif
    }

    private func loadRewardedAd() {
        #if canImport(GoogleMobileAds)
        DispatchQueue.main.async { [weak self] in
            guard let self = self else { return }
            guard self.adsReady, !self.adLoading, self.rewardedAd == nil else { return }
            self.adLoading = true
            Task { @MainActor [weak self] in
                guard let self = self else { return }
                do {
                    let ad = try await RewardedAd.load(
                        with: Self.rewardedUnitId,
                        request: Request()
                    )
                    ad.fullScreenContentDelegate = self
                    self.rewardedAd = ad
                } catch {
                    self.rewardedAd = nil
                }
                self.adLoading = false
            }
        }
        #endif
    }

    // MARK: - Rewarded Ad
    @objc public func showRewarded(_ call: CAPPluginCall) {
        #if canImport(GoogleMobileAds)
        DispatchQueue.main.async { [weak self] in
            guard let self = self else {
                call.reject("ad_not_ready")
                return
            }
            if self.adShowing {
                call.reject("ad_busy")
                return
            }
            guard let ad = self.rewardedAd, let rootVC = self.bridge?.viewController else {
                let wasLoading = self.adLoading
                if !self.adsInitStarted {
                    self.gatherConsentThenInitAds()
                } else {
                    self.loadRewardedAd()
                }
                call.reject(wasLoading ? "ad_loading" : "ad_not_ready")
                return
            }

            self.rewardedAd = nil
            self.adShowing = true
            self.activeAdCall = call
            self.activeAdEarnedReward = false

            ad.present(from: rootVC) { [weak self] in
                self?.activeAdEarnedReward = true
            }
        }
        #else
        call.reject("ad_not_ready")
        #endif
    }

    // MARK: - StoreKit 2 Purchase
    @objc public func purchase(_ call: CAPPluginCall) {
        guard let pid = call.getString("productId"), !pid.isEmpty else {
            call.reject("no_product")
            return
        }
        Task {
            do {
                let products = try await Product.products(for: [pid])
                guard let product = products.first else {
                    call.reject("product_not_found")
                    return
                }
                let result = try await product.purchase()
                switch result {
                case .success(let verification):
                    let tx = try Self.checkVerified(verification)
                    await tx.finish()
                    call.resolve(["purchases": [Self.txToJS(tx)]])
                case .userCancelled:
                    call.reject("canceled")
                case .pending:
                    let pendingObj: JSObject = [
                        "state": 2,
                        "products": [pid],
                        "token": "pending_\(pid)_\(Int(Date().timeIntervalSince1970))",
                        "acknowledged": false,
                        "orderId": ""
                    ]
                    call.resolve(["purchases": [pendingObj]])
                @unknown default:
                    call.reject("purchase_failed_unknown")
                }
            } catch {
                call.reject("purchase_failed_\(error.localizedDescription)")
            }
        }
    }

    // MARK: - StoreKit 2 Query Purchases
    @objc public func queryPurchases(_ call: CAPPluginCall) {
        Task {
            let list = await Self.collectActivePurchases()
            call.resolve(["purchases": list])
        }
    }

    // MARK: - StoreKit 2 Restore Purchases (Apple 심사 필수)
    @objc public func restorePurchases(_ call: CAPPluginCall) {
        Task {
            do {
                try await AppStore.sync()
                let list = await Self.collectActivePurchases()
                var restoredIds: [String] = []
                for item in list {
                    if let products = item["products"] as? [String] {
                        restoredIds.append(contentsOf: products)
                    }
                }
                call.resolve([
                    "purchases": list,
                    "restored": restoredIds
                ])
            } catch {
                call.reject("restore_failed_\(error.localizedDescription)")
            }
        }
    }

    // StoreKit 2 는 purchase() 시점에 transaction.finish() 처리하므로 안전 no-op 유지
    @objc public func consume(_ call: CAPPluginCall) {
        call.resolve()
    }

    @objc public func acknowledge(_ call: CAPPluginCall) {
        call.resolve()
    }

    // MARK: - External URL (개인정보처리방침 등 허용된 주소만)
    @objc public func openUrl(_ call: CAPPluginCall) {
        guard let urlStr = call.getString("url"),
              urlStr.hasPrefix(Self.allowedUrlPrefix),
              let url = URL(string: urlStr) else {
            call.reject("bad_url")
            return
        }
        DispatchQueue.main.async {
            UIApplication.shared.open(url, options: [:]) { ok in
                if ok {
                    call.resolve()
                } else {
                    call.reject("open_failed")
                }
            }
        }
    }

    // MARK: - Helpers
    private static func checkVerified<T>(_ result: VerificationResult<T>) throws -> T {
        switch result {
        case .verified(let safe):
            return safe
        case .unverified(_, let error):
            throw error
        }
    }

    private static func txToJS(_ tx: Transaction) -> JSObject {
        return [
            "state": 1,
            "products": [tx.productID],
            "token": String(tx.id),
            "acknowledged": true,
            "orderId": String(tx.originalID)
        ]
    }

    private static func collectActivePurchases() async -> [JSObject] {
        var seenTokens = Set<String>()
        var out: [JSObject] = []

        for await result in Transaction.currentEntitlements {
            if case .verified(let tx) = result,
               tx.revocationDate == nil,
               allProductIds.contains(tx.productID) {
                let tok = String(tx.id)
                if seenTokens.insert(tok).inserted {
                    out.append(txToJS(tx))
                }
            }
        }

        for await result in Transaction.unfinished {
            if case .verified(let tx) = result,
               tx.revocationDate == nil,
               allProductIds.contains(tx.productID) {
                let tok = String(tx.id)
                if seenTokens.insert(tok).inserted {
                    out.append(txToJS(tx))
                }
                await tx.finish()
            }
        }

        return out
    }
}

#if canImport(GoogleMobileAds)
extension AppBridgePlugin: FullScreenContentDelegate {
    public func adDidDismissFullScreenContent(_ ad: FullScreenPresentingAd) {
        let call = activeAdCall
        let rewarded = activeAdEarnedReward
        activeAdCall = nil
        activeAdEarnedReward = false
        adShowing = false
        call?.resolve(["rewarded": rewarded])
        loadRewardedAd()
    }

    public func ad(_ ad: FullScreenPresentingAd, didFailToPresentFullScreenContentWithError error: Error) {
        let call = activeAdCall
        activeAdCall = nil
        activeAdEarnedReward = false
        adShowing = false
        call?.reject("ad_show_failed")
        loadRewardedAd()
    }
}
#endif
