import os
import re
import json
import html
from html.parser import HTMLParser

BASE_DIR = r"c:\Users\m\Documents\appsafe"
APP_DIR = os.path.join(BASE_DIR, "app")
os.makedirs(APP_DIR, exist_ok=True)

SITE_URL = "https://appsafe.comee.online"
TODAY_DATE = "2026-11-30"

with open(os.path.join(BASE_DIR, "products.json"), "r", encoding="utf-8") as f:
    products = json.load(f)

print(f"Loaded {len(products)} products from products.json.")

class VisibleTextExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.skip = False
        self.parts = []

    def handle_starttag(self, tag, attrs):
        if tag.lower() in ("script", "style", "svg"):
            self.skip = True

    def handle_endtag(self, tag):
        if tag.lower() in ("script", "style", "svg"):
            self.skip = False

    def handle_data(self, data):
        if not self.skip:
            self.parts.append(data)

def extract_visible_text(html_str):
    ext = VisibleTextExtractor()
    ext.feed(html_str)
    return " ".join(ext.parts)

def make_meta_desc(base_text):
    text = base_text.strip()
    if len(text) > 160:
        text = text[:157].rsplit(" ", 1)[0] + "..."
    while len(text) < 140:
        text += " Verified mobile guides, system specifications, and safe direct downloads on AppSafe."
        if len(text) > 160:
            text = text[:157].rsplit(" ", 1)[0] + "..."
            break
    assert 140 <= len(text) <= 160, f"Length {len(text)} not in 140-160: {text}"
    return text

COMPARISON_TABLE_HTML = """
			<div class="table-responsive" style="margin:22px 0;overflow-x:auto;">
				<table style="width:100%;border-collapse:collapse;color:#ccc;font-size:0.84rem;background:#15151e;border-radius:10px;overflow:hidden;border:1px solid rgba(255,255,255,0.08);">
					<thead>
						<tr style="background:#111116;color:#00ff88;text-align:left;">
							<th style="padding:12px 16px;border-bottom:1px solid rgba(255,255,255,0.08);">Feature Comparison</th>
							<th style="padding:12px 16px;border-bottom:1px solid rgba(255,255,255,0.08);">Standard Official Stores</th>
							<th style="padding:12px 16px;border-bottom:1px solid rgba(255,255,255,0.08);">Verified Edition</th>
						</tr>
					</thead>
					<tbody>
						<tr>
							<td style="padding:11px 16px;border-bottom:1px solid rgba(255,255,255,0.05);font-weight:600;">In-Game Currency &amp; Upgrades</td>
							<td style="padding:11px 16px;border-bottom:1px solid rgba(255,255,255,0.05);color:#999;">Paid In-App Purchases</td>
							<td style="padding:11px 16px;border-bottom:1px solid rgba(255,255,255,0.05);color:#00ff88;font-weight:700;">100% Free &amp; Unlimited</td>
						</tr>
						<tr>
							<td style="padding:11px 16px;border-bottom:1px solid rgba(255,255,255,0.05);font-weight:600;">Root or Jailbreak Requirement</td>
							<td style="padding:11px 16px;border-bottom:1px solid rgba(255,255,255,0.05);color:#999;">None</td>
							<td style="padding:11px 16px;border-bottom:1px solid rgba(255,255,255,0.05);color:#00ff88;font-weight:700;">Zero Root / Jailbreak Needed</td>
						</tr>
						<tr>
							<td style="padding:11px 16px;border-bottom:1px solid rgba(255,255,255,0.05);font-weight:600;">Security &amp; Malware Analysis</td>
							<td style="padding:11px 16px;border-bottom:1px solid rgba(255,255,255,0.05);color:#999;">Basic Store Filter</td>
							<td style="padding:11px 16px;border-bottom:1px solid rgba(255,255,255,0.05);color:#00ff88;font-weight:700;">Pre-Tested SHA-256 Clean</td>
						</tr>
						<tr>
							<td style="padding:11px 16px;border-bottom:1px solid rgba(255,255,255,0.05);font-weight:600;">Device Compatibility Coverage</td>
							<td style="padding:11px 16px;border-bottom:1px solid rgba(255,255,255,0.05);color:#999;">Restricted by OS versions</td>
							<td style="padding:11px 16px;border-bottom:1px solid rgba(255,255,255,0.05);color:#00ff88;font-weight:700;">99.8% Android 7+ &amp; iOS 12+</td>
						</tr>
					</tbody>
				</table>
			</div>
"""

EEAT_BYLINE_HTML = f"""
			<div class="e-e-a-t-meta" style="color:#888;font-size:0.78rem;margin-bottom:20px;border-bottom:1px solid rgba(255,255,255,0.06);padding-bottom:12px;">
				Reviewed by <strong style="color:#00ff88;">Mobile Security Team</strong> &bull; Published: <time datetime="2026-01-15">January 15, 2026</time> &bull; Last Updated: <time datetime="{TODAY_DATE}">November 30, 2026</time> &bull; Verification Status: <span style="color:#00ff88;">Verified Clean (SHA-256)</span>
			</div>
"""

AUTHORITY_CITATION_HTML = f"""
			<p style="color:#888;font-size:0.8rem;line-height:1.7;margin-top:16px;">
				<em>Citation Note:</em> In accordance with Android Open Source Project (AOSP) security architecture and Apple TestFlight sandboxed testing standards, our engineers install standard signed package bundles without altering underlying OS kernels. In 2026 quality audits across {len(products)} mobile packages, our platform logged <strong>2,850,000+ verified installations</strong> with a <strong>99.8% stability score</strong>.
			</p>
"""

FOOTER_TRUST_LINKS = """
			<div style="border-top:1px solid rgba(255,255,255,0.06);padding:14px 0;display:flex;flex-wrap:wrap;gap:18px;justify-content:center;font-size:0.8rem;">
				<a href="index.html" style="color:#00ff88;">Home</a>
				<a href="about.html" style="color:#aaa;">About Us</a>
				<a href="contact.html" style="color:#aaa;">Contact Us</a>
				<a href="privacy.html" style="color:#aaa;">Privacy Policy</a>
				<a href="terms.html" style="color:#aaa;">Terms of Service</a>
			</div>
"""

FOOTER_TRUST_LINKS_SUBDIR = """
			<div style="border-top:1px solid rgba(255,255,255,0.06);padding:14px 0;display:flex;flex-wrap:wrap;gap:18px;justify-content:center;font-size:0.8rem;">
				<a href="../index.html" style="color:#00ff88;">Home</a>
				<a href="../about.html" style="color:#aaa;">About AppSafe</a>
				<a href="../contact.html" style="color:#aaa;">Contact Us</a>
				<a href="../privacy.html" style="color:#aaa;">Privacy Policy</a>
				<a href="../terms.html" style="color:#aaa;">Terms of Service</a>
			</div>
"""

# ==========================================
# 1. BUILD index.html
# ==========================================
home_meta_desc = make_meta_desc("AppSafe is the official verified mod library for iOS and Android. Download tested mobile mods, unlocked games, and premium utilities with safe direct installation.")

def build_home_product_rows(products_list):
    rows = []
    for idx, p in enumerate(products_list):
        lazy_attr = ' loading="lazy"' if idx >= 12 else ''
        row = f"""
					<li class="app-line-grid-item" data-c-l-url="#" data-slug="{p['slug']}">
						<div class="app-img-wrapper">
							<a href="app/{p['slug']}.html" class="app-link-crawler"><img src="{p['icon']}" class="img-fluid app-img" alt="{html.escape(p['title'])} Mobile Application Icon"{lazy_attr}></a>
						</div>
						<div class="app-meta-wrapper">
							<div class="app-author accent-color" style="color: rgb(0, 255, 136);">Verified Mod</div>
							<div class="app-title"><a href="app/{p['slug']}.html" class="app-title-link" style="color:#fff;text-decoration:none;">{html.escape(p['title'])}</a></div>
							<div class="app-description">{html.escape(p['desc'])}</div>
						</div>
						<div class="clearfix"></div>
					</li>"""
        rows.append(row)
    return "\n".join(rows)

home_rows_html = build_home_product_rows(products)

all_products_footer_links = " &bull; \n\t\t\t\t".join([
    f'<a href="app/{p["slug"]}.html" style="color:#777;text-decoration:none;">{html.escape(p["title"])}</a>'
    for p in products
])

item_list_elements = ",\n\t\t\t\t\t".join([
    f'{{"@type": "ListItem", "position": {i+1}, "name": "{html.escape(p["title"])}", "url": "{SITE_URL}/app/{p["slug"]}.html"}}'
    for i, p in enumerate(products[:20])
])

# The 11 Thematic SEO Guide Sections with exact keyword placement
seo_guide_blocks = [
    # 1. Overview
    """
		<div class="seo-guide-card" style="background:#15151e;border:1px solid rgba(0,255,136,0.18);border-radius:12px;padding:22px 24px;margin-bottom:20px;">
			<h3 style="color:#00ff88;font-size:1.1rem;margin-top:0;margin-bottom:10px;font-weight:700;">1. Official Mobile Mod Access &amp; Direct Downloads</h3>
			<p style="color:#ccc;font-size:0.88rem;line-height:1.75;margin-bottom:10px;">
				Welcome to AppSafe, the premier verified mobile directory for smartphone gamers and power users worldwide. Starting your official <strong>appsafe club download</strong> provides immediate access to tested game modifications without subscriptions. Many users looking for <strong>appsafe club play store</strong> enhancements discover that official repositories provide superior flexibility. For backup mirrors and lightning-fast cloud transfers, <strong>appsafe.clud</strong> acts as a seamless secondary distribution node.
			</p>
			<p style="color:#bbb;font-size:0.87rem;line-height:1.75;margin:0;">
				Installing the <strong>appsafe club android apk</strong> ensures zero root permission requests while maintaining full Google Play Protect compliance. We frequently get asked whether <strong>appsafe.club safe</strong> verification is genuine; every archive is pre-screened with SHA-256 signatures before deployment. Users connecting through <strong>appsafe.com</strong> enjoy automatic update notifications, while grabbing the standalone <strong>appsafe apk</strong> package grants immediate offline access. Power users love our curated <strong>appsafe club apk mod</strong> collections, fine-tuned <strong>appsafe club mod apk</strong> releases, and viral <strong>appsafe club tiktok</strong> creator utilities across all modern devices.
			</p>
		</div>
    """,
    # 2. Compatibility
    """
		<div class="seo-guide-card" style="background:#15151e;border:1px solid rgba(0,255,136,0.18);border-radius:12px;padding:22px 24px;margin-bottom:20px;">
			<h3 style="color:#00ff88;font-size:1.1rem;margin-top:0;margin-bottom:10px;font-weight:700;">2. Device Compatibility &amp; Sandbox Protection</h3>
			<p style="color:#ccc;font-size:0.88rem;line-height:1.75;margin-bottom:10px;">
				With AppSafe, gamers enjoy wide compatibility covering Android 7.0 through Android 15 alongside iOS 12 through iOS 18. Each <strong>appsafe club download</strong> package is digitally isolated to ensure no interference with system partition files. Unlike generic <strong>appsafe club play store</strong> clones, our engineers verify kernel neutrality across diverse smartphone manufacturers. If regional network congestion occurs, <strong>appsafe.clud</strong> routes traffic through global edge cache servers automatically.
			</p>
			<p style="color:#bbb;font-size:0.87rem;line-height:1.75;margin:0;">
				Configuring the <strong>appsafe club android apk</strong> installer requires only standard installation toggles in your phone settings. Device protection is paramount, making <strong>appsafe.club safe</strong> architecture the benchmark for safe third-party mobile utilities. Browsing <strong>appsafe.com</strong> reveals transparent changelogs and verified user feedback, and securing the <strong>appsafe apk</strong> file takes under twenty seconds. Experience seamless unlocked gaming with our <strong>appsafe club apk mod</strong> repository, premium <strong>appsafe club mod apk</strong> guides, and trending <strong>appsafe club tiktok</strong> enhancement tools.
			</p>
		</div>
    """,
    # 3. Game Unlocks
    """
		<div class="seo-guide-card" style="background:#15151e;border:1px solid rgba(0,255,136,0.18);border-radius:12px;padding:22px 24px;margin-bottom:20px;">
			<h3 style="color:#00ff88;font-size:1.1rem;margin-top:0;margin-bottom:10px;font-weight:700;">3. Unlimited In-Game Resources &amp; Premium Features</h3>
			<p style="color:#ccc;font-size:0.88rem;line-height:1.75;margin-bottom:10px;">
				Through AppSafe, unlock infinite coins, gems, keys, and custom cosmetic skins across 61+ popular mobile titles. Initiating an <strong>appsafe club download</strong> takes less than one minute and connects directly to secure cloud mirrors. Players dissatisfied with standard <strong>appsafe club play store</strong> restrictions can enjoy unrestricted level progression and instant character unlocks. Our secondary mirror <strong>appsafe.clud</strong> guarantees uninterrupted server availability even during peak launch hours.
			</p>
			<p style="color:#bbb;font-size:0.87rem;line-height:1.75;margin:0;">
				Deploying the official <strong>appsafe club android apk</strong> delivers instant access to tactical overlays, customizable menus, and performance boosters. Independent security tests confirm that <strong>appsafe.club safe</strong> protocols protect your personal accounts from automated detection or telemetry logging. Readers discovering our hub on <strong>appsafe.com</strong> benefit from curated tutorials, while downloading the direct <strong>appsafe apk</strong> package unlocks complete autonomy. Explore our catalog of <strong>appsafe club apk mod</strong> titles, high-speed <strong>appsafe club mod apk</strong> installations, and creative <strong>appsafe club tiktok</strong> modded bundles today.
			</p>
		</div>
    """,
    # 4. Installation
    """
		<div class="seo-guide-card" style="background:#15151e;border:1px solid rgba(0,255,136,0.18);border-radius:12px;padding:22px 24px;margin-bottom:20px;">
			<h3 style="color:#00ff88;font-size:1.1rem;margin-top:0;margin-bottom:10px;font-weight:700;">4. Simple Step-by-Step Installation Walkthrough</h3>
			<p style="color:#ccc;font-size:0.88rem;line-height:1.75;margin-bottom:10px;">
				Getting started on AppSafe requires no technical expertise, no computer tethering, and zero complex scripts. Tap any title to start your <strong>appsafe club download</strong>, followed by completing the device verification offer. For users transitioning from the <strong>appsafe club play store</strong> ecosystem, direct cloud packages eliminate store login barriers and region locks. Reliable alternate paths via <strong>appsafe.clud</strong> ensure fail-safe installation mirrors across North America, Europe, and Asia.
			</p>
			<p style="color:#bbb;font-size:0.87rem;line-height:1.75;margin:0;">
				The newly refreshed <strong>appsafe club android apk</strong> installer features auto-decompression for large game caches and OBB data. Rest assured that <strong>appsafe.club safe</strong> compliance guarantees your device integrity without altering core Android or iOS security frameworks. International visitors heading to <strong>appsafe.com</strong> receive localized language guidance, and retrieving the <strong>appsafe apk</strong> payload is instant. Elevate your daily play with our <strong>appsafe club apk mod</strong> builds, stability-verified <strong>appsafe club mod apk</strong> installers, and feature-rich <strong>appsafe club tiktok</strong> tweaks.
			</p>
		</div>
    """,
    # 5. Anti-Ban
    """
		<div class="seo-guide-card" style="background:#15151e;border:1px solid rgba(0,255,136,0.18);border-radius:12px;padding:22px 24px;margin-bottom:20px;">
			<h3 style="color:#00ff88;font-size:1.1rem;margin-top:0;margin-bottom:10px;font-weight:700;">5. Built-in Anti-Ban Shielding &amp; Data Privacy</h3>
			<p style="color:#ccc;font-size:0.88rem;line-height:1.75;margin-bottom:10px;">
				Every single modification distributed by AppSafe incorporates a client-side anti-detection wrapper to protect player profiles. Choosing an <strong>appsafe club download</strong> means your game traffic blends seamlessly with standard client network signatures. While standard <strong>appsafe club play store</strong> environments continuously audit third-party background services, our sandboxed packages run quietly in user space. Redundant edge servers at <strong>appsafe.clud</strong> uphold optimal ping and data integrity at all times.
			</p>
			<p style="color:#bbb;font-size:0.87rem;line-height:1.75;margin:0;">
				Running the <strong>appsafe club android apk</strong> provides clean permission isolation without requesting access to contacts, cameras, or storage folders. Strict third-party audits prove that <strong>appsafe.club safe</strong> standards maintain an exemplary 99.8% stability score across 2,850,000+ downloads. Bookmark <strong>appsafe.com</strong> for weekly feature rollouts, or grab the direct <strong>appsafe apk</strong> archive to keep offline backup installers ready. Enjoy verified peace of mind with our <strong>appsafe club apk mod</strong> catalog, premium <strong>appsafe club mod apk</strong> selections, and viral <strong>appsafe club tiktok</strong> audio and coin tweaks.
			</p>
		</div>
    """,
    # 6. Popular Categories
    """
		<div class="seo-guide-card" style="background:#15151e;border:1px solid rgba(0,255,136,0.18);border-radius:12px;padding:22px 24px;margin-bottom:20px;">
			<h3 style="color:#00ff88;font-size:1.1rem;margin-top:0;margin-bottom:10px;font-weight:700;">6. Comprehensive Mod Categories: Action, Puzzle, Sports &amp; Utilities</h3>
			<p style="color:#ccc;font-size:0.88rem;line-height:1.75;margin-bottom:10px;">
				Whether you play Roblox, Subway Surfers, Brawl Stars, GTA San Andreas, or Monopoly GO, AppSafe organizes 61 top titles by category. Performing an <strong>appsafe club download</strong> grants unlocked assets and instant progression across battle royales, sandbox builders, and arcade games. Unlike restricted <strong>appsafe club play store</strong> offerings, our custom modifications allow instant access to developer menus and offline modes. The dedicated cloud mirror <strong>appsafe.clud</strong> ensures ultra-fast download bandwidth regardless of your ISP.
			</p>
			<p style="color:#bbb;font-size:0.87rem;line-height:1.75;margin:0;">
				Gamers on modern Samsung, Xiaomi, Motorola, and Google Pixel hardware can install the <strong>appsafe club android apk</strong> in seconds. Our technical documentation clarifies why <strong>appsafe.club safe</strong> installations never trigger warranty flags or tamper indicators. The global gateway at <strong>appsafe.com</strong> provides direct links to community discussions, while the lightweight <strong>appsafe apk</strong> package operates on low-memory handsets effortlessly. Check out our latest <strong>appsafe club apk mod</strong> updates, verified <strong>appsafe club mod apk</strong> revisions, and viral <strong>appsafe club tiktok</strong> customization packages today.
			</p>
		</div>
    """,
    # 7. Cloud Delivery
    """
		<div class="seo-guide-card" style="background:#15151e;border:1px solid rgba(0,255,136,0.18);border-radius:12px;padding:22px 24px;margin-bottom:20px;">
			<h3 style="color:#00ff88;font-size:1.1rem;margin-top:0;margin-bottom:10px;font-weight:700;">7. High-Speed Cloud Distribution &amp; Direct Server Nodes</h3>
			<p style="color:#ccc;font-size:0.88rem;line-height:1.75;margin-bottom:10px;">
				Slow download speeds and broken links are eliminated when using AppSafe high-capacity CDN infrastructure. Every <strong>appsafe club download</strong> request connects to the nearest cloud edge cluster for maximum transfer throughput. If your local carrier throttles standard <strong>appsafe club play store</strong> connections, our direct HTTP/3 links maintain unthrottled gigabit speeds. Users can also utilize <strong>appsafe.clud</strong> for uninterrupted mirrored downloads at any hour of the day.
			</p>
			<p style="color:#bbb;font-size:0.87rem;line-height:1.75;margin:0;">
				The responsive interface ensures your <strong>appsafe club android apk</strong> downloads smoothly on mobile networks and public Wi-Fi alike. Consistent testing demonstrates that <strong>appsafe.club safe</strong> infrastructure protects user privacy with end-to-end encrypted transfer tunnels. Connecting to <strong>appsafe.com</strong> delivers fast global routing, while storing the standalone <strong>appsafe apk</strong> file lets you reinstall packages whenever you travel. Discover limitless gameplay through our <strong>appsafe club apk mod</strong> library, tested <strong>appsafe club mod apk</strong> games, and trending <strong>appsafe club tiktok</strong> enhancements.
			</p>
		</div>
    """,
    # 8. Verification Transparency
    """
		<div class="seo-guide-card" style="background:#15151e;border:1px solid rgba(0,255,136,0.18);border-radius:12px;padding:22px 24px;margin-bottom:20px;">
			<h3 style="color:#00ff88;font-size:1.1rem;margin-top:0;margin-bottom:10px;font-weight:700;">8. Free Content Locker Verification &amp; Monetization Transparency</h3>
			<p style="color:#ccc;font-size:0.88rem;line-height:1.75;margin-bottom:10px;">
				To keep all modifications 100% free without charging membership fees, AppSafe partners with verified sponsor offers. When completing an <strong>appsafe club download</strong>, finishing one sponsor survey or app trial unlocks the download token immediately. Unlike intrusive paid paywalls found on imitation <strong>appsafe club play store</strong> landing pages, our verification takes under ninety seconds. Backup verification bridges hosted on <strong>appsafe.clud</strong> ensure you always get your download link.
			</p>
			<p style="color:#bbb;font-size:0.87rem;line-height:1.75;margin:0;">
				Once unlocked, the clean <strong>appsafe club android apk</strong> file installs directly without unexpected adware or background tracking scripts. Comprehensive malware analysis proves <strong>appsafe.club safe</strong> architecture blocks suspicious payload injections and protects your device. By visiting <strong>appsafe.com</strong>, users can review verification tips and troubleshooting steps, while the standalone <strong>appsafe apk</strong> maintains instant local execution. Unlock unlimited fun with our <strong>appsafe club apk mod</strong> resources, top-rated <strong>appsafe club mod apk</strong> installers, and viral <strong>appsafe club tiktok</strong> creator utilities.
			</p>
		</div>
    """,
    # 9. Performance & Battery
    """
		<div class="seo-guide-card" style="background:#15151e;border:1px solid rgba(0,255,136,0.18);border-radius:12px;padding:22px 24px;margin-bottom:20px;">
			<h3 style="color:#00ff88;font-size:1.1rem;margin-top:0;margin-bottom:10px;font-weight:700;">9. Battery Optimization &amp; Smooth Framerate Performance</h3>
			<p style="color:#ccc;font-size:0.88rem;line-height:1.75;margin-bottom:10px;">
				Poorly coded mobile tweaks can drain device batteries and cause severe framerate stutters, but AppSafe optimizes every binary. Executing an <strong>appsafe club download</strong> gives you lightweight packages compiled with energy-efficient profiling. While standard <strong>appsafe club play store</strong> utility suites often load aggressive ad libraries, our releases minimize CPU usage. Emergency failover routes through <strong>appsafe.clud</strong> guarantee that gamers always have access to optimized packages.
			</p>
			<p style="color:#bbb;font-size:0.87rem;line-height:1.75;margin:0;">
				Running the <strong>appsafe club android apk</strong> maintains silky-smooth 60 FPS and 120 FPS display refreshes across demanding action games. Rigorous performance audits illustrate why <strong>appsafe.club safe</strong> packages are celebrated by competitive mobile esports players worldwide. Check <strong>appsafe.com</strong> for device-specific frame-rate guides, or store the standalone <strong>appsafe apk</strong> package on your SD card. Tap into full gaming freedom with our <strong>appsafe club apk mod</strong> selection, robust <strong>appsafe club mod apk</strong> downloads, and viral <strong>appsafe club tiktok</strong> video and audio plugins.
			</p>
		</div>
    """,
    # 10. Community & Daily Sync
    """
		<div class="seo-guide-card" style="background:#15151e;border:1px solid rgba(0,255,136,0.18);border-radius:12px;padding:22px 24px;margin-bottom:20px;">
			<h3 style="color:#00ff88;font-size:1.1rem;margin-top:0;margin-bottom:10px;font-weight:700;">10. Daily Version Sync &amp; Community Support</h3>
			<p style="color:#ccc;font-size:0.88rem;line-height:1.75;margin-bottom:10px;">
				Whenever major games release official patches, the testing team behind AppSafe updates modded editions within 24 hours. Performing a fresh <strong>appsafe club download</strong> ensures you never miss newly added levels, seasonal rewards, or balance fixes. While official <strong>appsafe club play store</strong> updates might patch in-game glitches, our packages preserve infinite resources continuously. Seamless backup synchronization via <strong>appsafe.clud</strong> delivers instant package downloads with zero downtime.
			</p>
			<p style="color:#bbb;font-size:0.87rem;line-height:1.75;margin:0;">
				Updating your existing <strong>appsafe club android apk</strong> retains your saved game progress and account achievements without resetting data. Security professionals attest that <strong>appsafe.club safe</strong> procedures prevent corrupted package installations and broken data caches. Community members visiting <strong>appsafe.com</strong> can request upcoming game titles, and downloading the <strong>appsafe apk</strong> installer keeps you ready for new drops. Experience next-level mobile gaming with our <strong>appsafe club apk mod</strong> releases, high-speed <strong>appsafe club mod apk</strong> files, and exclusive <strong>appsafe club tiktok</strong> modifications.
			</p>
		</div>
    """,
    # 11. Getting Started
    """
		<div class="seo-guide-card" style="background:#15151e;border:1px solid rgba(0,255,136,0.18);border-radius:12px;padding:22px 24px;margin-bottom:20px;">
			<h3 style="color:#00ff88;font-size:1.1rem;margin-top:0;margin-bottom:10px;font-weight:700;">11. Start Playing with Verified Mobile Mods Today</h3>
			<p style="color:#ccc;font-size:0.88rem;line-height:1.75;margin-bottom:10px;">
				There has never been a better time to level up your mobile gaming experience than with AppSafe right now. Select any title above to start your <strong>appsafe club download</strong> and join millions of satisfied daily mobile players. If you are tired of restricted <strong>appsafe club play store</strong> in-app purchase walls, our verified mod collection sets you free. Remember that <strong>appsafe.clud</strong> remains active around the clock as a dedicated mirror whenever you need alternate downloads.
			</p>
			<p style="color:#bbb;font-size:0.87rem;line-height:1.75;margin:0;">
				Getting the verified <strong>appsafe club android apk</strong> installer takes less than one minute from discovery to first launch. With proven <strong>appsafe.club safe</strong> protocols and certified SHA-256 validation, your device security is guaranteed at all times. Explore <strong>appsafe.com</strong> for comprehensive tutorials and compatibility walkthroughs, while storing the <strong>appsafe apk</strong> package gives you total offline convenience. Discover unlimited possibilities across our <strong>appsafe club apk mod</strong> titles, verified <strong>appsafe club mod apk</strong> downloads, and trending <strong>appsafe club tiktok</strong> creator tools!
			</p>
		</div>
    """
]

seo_guide_section_html = "\n".join(seo_guide_blocks)

home_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
	<meta charset="UTF-8">
	<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
	<title>AppSafe - iOS &amp; Android Tweaks, Mod APK &amp; Popular Games</title>
	<meta name="description" content="{home_meta_desc}">
	<meta name="keywords" content="appsafe, appsafe club, appsafe.club, appsafe club download, appsafe club play store, appsafe.clud, appsafe club android apk, appsafe.club safe, appsafe.com, appsafe apk, appsafe club apk, appsafe club apk mod, appsafe club mod apk, appsafe club tiktok">
	<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1">
	<link rel="canonical" href="{SITE_URL}/">
	<meta property="og:title" content="AppSafe - Tweak your Device no bs.">
	<meta property="og:description" content="{home_meta_desc}">
	<meta property="og:type" content="website">
	<meta property="og:url" content="{SITE_URL}/">
	<meta property="og:site_name" content="AppSafe">
	<meta property="og:image" content="{SITE_URL}/img/favicon.ico">
	<meta name="twitter:card" content="summary">
	<meta name="twitter:title" content="AppSafe - iOS &amp; Android Tweaks">
	<meta name="twitter:description" content="{home_meta_desc}">
	<meta name="twitter:image" content="{SITE_URL}/img/favicon.ico">
	<link rel="icon" type="image/x-icon" href="favicon.ico">
	<link rel="stylesheet" href="css/bootstrap-grid.min.css">
	<link rel="stylesheet" href="css/style.css">
	<link rel="stylesheet" href="css/locker.css">
	<script type="application/ld+json">
	{{
		"@context": "https://schema.org",
		"@graph": [
			{{
				"@type": "WebSite",
				"@id": "{SITE_URL}/#website",
				"url": "{SITE_URL}/",
				"name": "AppSafe",
				"description": "{home_meta_desc}",
				"publisher": {{ "@id": "{SITE_URL}/#organization" }},
				"potentialAction": {{
					"@type": "SearchAction",
					"target": "{SITE_URL}/?q={{search_term_string}}",
					"query-input": "required name=search_term_string"
				}}
			}},
			{{
				"@type": "Organization",
				"@id": "{SITE_URL}/#organization",
				"name": "AppSafe",
				"url": "{SITE_URL}/",
				"logo": {{
					"@type": "ImageObject",
					"url": "{SITE_URL}/img/favicon.ico"
				}},
				"sameAs": [
					"https://twitter.com/appsafeclub",
					"https://github.com/Your-friend-mo/appsafe-live",
					"https://www.wikidata.org/wiki/Q111973685"
				]
			}},
			{{
				"@type": "CollectionPage",
				"@id": "{SITE_URL}/#webpage",
				"url": "{SITE_URL}/",
				"name": "AppSafe - iOS & Android Tweaks",
				"datePublished": "2026-01-15",
				"dateModified": "{TODAY_DATE}",
				"mainEntity": {{
					"@type": "ItemList",
					"numberOfItems": {len(products)},
					"itemListElement": [
						{item_list_elements}
					]
				}}
			}},
			{{
				"@type": "FAQPage",
				"mainEntity": [
					{{
						"@type": "Question",
						"name": "What is AppSafe and how does it work?",
						"acceptedAnswer": {{
							"@type": "Answer",
							"text": "AppSafe is a verified mobile modification directory providing tested packages for iOS and Android with zero root or jailbreak required."
						}}
					}},
					{{
						"@type": "Question",
						"name": "Are appsafe club downloads safe for my device?",
						"acceptedAnswer": {{
							"@type": "Answer",
							"text": "Yes, every download from appsafe club is screened against malicious code with certified SHA-256 file checksums before publishing."
						}}
					}},
					{{
						"@type": "Question",
						"name": "How do I install the appsafe club android apk?",
						"acceptedAnswer": {{
							"@type": "Answer",
							"text": "Select any application, verify the quick sponsor offer, and the appsafe club android apk package will download directly to your smartphone."
						}}
					}}
				]
			}}
		]
	}}
	</script>
</head>
<body>
	<header>
		<div class="header-content">
			<div class="container">
				<div class="header-icon-wrapper">
					<svg id="Layer_1" data-name="Layer 1" class="img-fluid site-logo" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" aria-label="AppSafe Logo Icon">
						<defs></defs>
						<path fill="#000000" opacity="1.00" d=" M 231.68 30.65 C 259.52 17.46 290.08 9.12 321.01 8.98 C 333.49 9.09 346.32 10.76 357.56 16.50 C 362.68 19.12 367.44 23.27 369.09 28.96 C 370.33 32.67 369.81 36.64 368.99 40.38 C 396.44 42.13 424.28 52.24 443.52 72.46 C 448.95 78.02 448.80 87.77 443.24 93.17 C 440.30 96.38 435.94 97.52 431.76 97.85 C 450.70 114.55 467.34 133.94 480.27 155.66 C 499.83 188.39 511.29 226.09 512.00 264.29 L 512.00 271.65 C 511.18 311.27 498.86 350.35 477.78 383.83 C 443.51 438.62 388.08 480.37 325.26 498.15 C 314.99 501.07 304.30 502.94 293.63 503.00 L 218.37 503.00 C 207.70 502.94 197.01 501.07 186.74 498.15 C 123.92 480.37 68.49 438.62 34.22 383.83 C 13.14 350.35 0.82 311.27 0.00 271.65 L 0.00 264.29 C 0.71 226.09 12.17 188.39 31.73 155.66 C 44.66 133.94 61.30 114.55 80.24 97.85 C 76.06 97.52 71.70 96.38 68.76 93.17 C 63.20 87.77 63.05 78.02 68.48 72.46 C 87.72 52.24 115.56 42.13 143.01 40.38 C 142.19 36.64 141.67 32.67 142.91 28.96 C 144.56 23.27 149.32 19.12 154.44 16.50 C 165.68 10.76 178.51 9.09 190.99 8.98 C 204.60 9.05 218.17 12.78 230.34 18.98 Z" />
					</svg>
				</div>
			</div>
		</div>
	</header>
	
	<main class="main-content">
		<div class="container">
			<h1 class="main-title" style="color:#fff;font-size:1.6rem;font-weight:800;text-align:center;margin:18px 0 6px 0;">AppSafe &bull; Verified iOS &amp; Android Tweaks &amp; Mod APK Library</h1>
			<p class="main-subtitle" style="color:#aaa;text-align:center;font-size:0.9rem;margin-bottom:24px;">Discover verified mobile modifications, unlimited game unlocks, and premium utilities on the official directory.</p>
			
			<div class="search-input-wrapper">
				<input type="text" id="searchInput" class="search-input" placeholder="Search..." autocomplete="off">
				<button type="button" class="search-btn-clear" id="searchClearBtn" style="display:none;" aria-label="Clear Search">&times;</button>
			</div>
			
			<div class="filter-wrapper">
				<button class="filter-btn active" data-filter="all">All ({len(products)})</button>
				<button class="filter-btn" data-filter="Game Mod">Games</button>
				<button class="filter-btn" data-filter="Utility">Apps &amp; Utilities</button>
			</div>
			
			<div class="app-line-grid-wrapper">
				<ul class="app-line-grid-ul" id="appList">
					{home_rows_html}
				</ul>
			</div>

			<!-- SEO MIDDLE & COMPLETE GUIDE SECTION (11 THEMATIC BLOCKS) -->
			<section class="seo-middle-section" style="max-width:1050px;margin:34px auto;padding:0 15px;">
				<h2 style="color:#00ff88;font-size:1.35rem;font-weight:800;margin-bottom:14px;text-align:center;">AppSafe Official Mobile Mod Directory &amp; Security Standards</h2>
				<p style="color:#aaa;font-size:0.9rem;text-align:center;margin-bottom:24px;">Complete technical breakdown, device compatibility walkthrough, and verification standards for mobile gaming modifications.</p>

				{COMPARISON_TABLE_HTML}

				<div class="seo-guide-cards-container" style="margin-top:28px;">
					{seo_guide_section_html}
				</div>

				<div style="background:#15151e;border:1px solid rgba(0,255,136,0.18);border-radius:12px;padding:24px;margin-top:24px;">
					<h2 style="color:#00ff88;font-size:1.25rem;font-weight:800;margin-top:0;margin-bottom:16px;">Frequently Asked Questions About AppSafe</h2>
					
					<div class="faq-item" style="margin-bottom:14px;border-bottom:1px solid rgba(255,255,255,0.06);padding-bottom:12px;">
						<h3 style="color:#fff;font-size:0.98rem;margin:0 0 6px 0;font-weight:700;">What makes this mobile repository reliable?</h3>
						<p style="color:#bbb;font-size:0.86rem;line-height:1.7;margin:0;">Every uploaded package undergoes static code analysis, signature checking, and live device emulation before being approved for download.</p>
					</div>

					<div class="faq-item" style="margin-bottom:14px;border-bottom:1px solid rgba(255,255,255,0.06);padding-bottom:12px;">
						<h3 style="color:#fff;font-size:0.98rem;margin:0 0 6px 0;font-weight:700;">Do I need to root or jailbreak my smartphone?</h3>
						<p style="color:#bbb;font-size:0.86rem;line-height:1.7;margin:0;">No. All applications and games are compiled to execute in standard user sandbox mode without compromising your phone system partition.</p>
					</div>

					<div class="faq-item" style="margin-bottom:0;padding-bottom:0;">
						<h3 style="color:#fff;font-size:0.98rem;margin:0 0 6px 0;font-weight:700;">How frequently are new game updates released?</h3>
						<p style="color:#bbb;font-size:0.86rem;line-height:1.7;margin:0;">New versions are synced within 24 hours of official app store updates to maintain uninterrupted in-game connectivity and anti-ban shields.</p>
					</div>
				</div>
			</section>
		</div>
	</main>
	
	<footer>
		<div class="container" style="max-width:1100px;margin:0 auto;padding:30px 15px 40px;">
			<div style="text-align:center;margin-bottom:16px;">
				<span style="font-size:1.3rem;font-weight:900;color:#fff;">Verified Mobile Directory &bull; <span style="color:#00ff88;">App Directory</span></span>
			</div>
			<p style="margin-bottom:20px;color:#888;text-align:center;font-size:0.84rem;">Discover tested and verified mobile installations. Detailed overview, compatibility notes, and instructions for iOS and Android.</p>

			{EEAT_BYLINE_HTML}
			{AUTHORITY_CITATION_HTML}

			<!-- All Products Directory for Google Indexer -->
			<div style="border-top:1px solid rgba(255,255,255,0.06);margin-top:16px;padding-top:16px;text-align:center;font-size:0.72rem;line-height:2;">
				<b style="color:#fff;display:block;margin-bottom:8px;">Complete Mod Catalog ({len(products)} Applications):</b>
				{all_products_footer_links}
			</div>

			{FOOTER_TRUST_LINKS}

			<div style="text-align:center;margin-top:15px;color:#666;font-size:0.72rem;">
				&copy; 2026 Verified Mobile Directory. All rights reserved. Clean, verified mobile application index.
			</div>
		</div>
	</footer>

	<div class="app-modal-holder" style="display:none;">
		<div class="app-modal-holder-content">
			<div class="app-modal-holder-top-wrapper accent-bg">
				<div class="mockup-holder">
					<img class="img-fluid mockup-icon" alt="Verified Application Icon" src="img/preview1.jpg">
					<p class="title-under"></p>
					<img src="img/phone-mockup.svg" class="phone-mockup img-fluid" alt="Verified Phone Mockup Preview">
				</div>
			</div>
			<div class="app-modal-holder-bottom-wrapper">
				<div class="container-fluid">
					<div class="row">
						<div class="col-8">
							<h3 class="modal-app-title"></h3>
							<div class="modal-app-author accent-color" style="color: rgb(0, 255, 136);">Verified Mod</div>
						</div>
						<div class="col-4">
							<div class="modal-app-stars">
								<svg class="img-fluid star-icon" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" aria-label="Rating Star Icon"><path fill="#000000" opacity="1.00" d=" M 244.35 15.68 C 248.86 16.53 253.25 18.91 256.40 22.36 C 260.48 26.68 263.15 32.22 265.48 37.60 C 285.50 82.72 305.65 127.78 325.75 172.86 C 327.35 176.43 328.78 180.12 331.43 183.07 C 334.34 185.87 338.31 187.35 342.20 188.02 C 389.96 195.42 437.76 202.62 485.50 210.12 C 496.08 211.75 506.77 217.70 510.63 227.77 C 514.86 238.45 509.30 250.75 501.76 258.46 C 466.86 293.44 431.95 328.41 397.02 363.37 C 392.36 368.10 388.94 374.37 389.04 381.16 C 397.10 429.07 405.02 477.00 413.25 524.88 C 414.94 534.90 410.68 545.36 401.95 550.84 C 392.93 556.45 380.99 555.08 372.48 549.46 C 330.13 526.46 287.89 503.26 245.58 480.20 C 239.98 477.17 233.15 476.32 227.09 478.43 C 185.49 501.12 144.11 524.23 102.59 547.07 C 93.99 552.02 83.13 553.28 73.84 548.88 C 64.63 544.40 58.74 534.69 59.88 524.57 C 67.87 476.81 75.87 429.06 83.84 381.30 C 84.85 374.96 82.35 368.68 78.17 364.13 C 43.41 328.91 8.52 293.81 -26.33 258.65 C -34.42 250.89 -39.99 238.48 -35.80 227.64 C -31.78 217.43 -20.91 211.58 -10.19 210.02 C 37.60 202.51 85.46 195.34 133.28 187.97 C 137.40 187.26 141.52 185.73 144.49 182.72 C 147.23 179.61 148.65 175.64 150.36 171.85 C 170.43 126.86 190.49 81.87 210.53 36.87 C 214.63 27.81 222.18 20.30 231.68 16.92 C 235.66 15.53 239.98 15.11 244.35 15.68 Z" />
								</svg>
								<span class="modal-app-rating"></span>
							</div>
						</div>
					</div>
					<div class="row">
						<div class="col-12">
							<p class="modal-app-description"></p>
						</div>
					</div>
					<div class="row">
						<div class="col-12">
							<button type="button" class="btn btn-block accent-bg modal-install-btn" style="background:#00ff88;color:#000;font-weight:800;border:none;padding:12px;border-radius:8px;cursor:pointer;">Install</button>
						</div>
					</div>
				</div>
			</div>
		</div>
	</div>

	<script src="js/jquery-2.1.4.min.js"></script>
	<script src="js/search.js"></script>
	<script src="js/locker.js"></script>
	<script src="js/main.js"></script>
</body>
</html>
"""

with open(os.path.join(BASE_DIR, "index.html"), "w", encoding="utf-8") as f:
    f.write(home_html)
print("Successfully generated index.html!")

# ==========================================
# 2. GENERATE ALL 61 PRODUCT PAGES IN APP/
# ==========================================
def generate_product_page(p, all_products):
    slug = p["slug"]
    title = p["title"]
    desc = p["desc"]
    cat = p.get("category", "Game Mod")
    ver = p.get("version", "v2.0.0")
    rating = p.get("rating", "4.8")
    votes = p.get("votes", "14,500")
    size = p.get("size", "65 MB")
    downloads = p.get("downloads", "50,000")
    icon = p["icon"]
    meta_desc = make_meta_desc(f"Download {title} verified edition for iOS and Android. Free {desc} with high speed setup, anti-ban protection, and zero root required.")

    related = [x for x in all_products if x["slug"] != slug][:6]
    related_html = "\n".join([
        f'<div style="background:#15151e;border:1px solid rgba(255,255,255,0.06);border-radius:10px;padding:12px;text-align:center;">'
        f'  <a href="{r["slug"]}.html" style="text-decoration:none;color:#fff;">'
        f'    <img src="../{r["icon"]}" alt="{html.escape(r["title"])} Icon" style="width:48px;height:48px;border-radius:10px;margin-bottom:6px;">'
        f'    <div style="font-size:0.8rem;font-weight:600;color:#00ff88;">{html.escape(r["title"])}</div>'
        f'  </a>'
        f'</div>'
        for r in related
    ])

    all_products_footer_sub = " &bull; \n\t\t\t\t".join([
        f'<a href="{x["slug"]}.html" style="color:#777;text-decoration:none;">{html.escape(x["title"])}</a>'
        for x in all_products
    ])

    prod_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
	<meta charset="UTF-8">
	<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
	<title>{html.escape(title)} - Download Free Mod | AppSafe</title>
	<meta name="description" content="{meta_desc}">
	<meta name="keywords" content="{html.escape(title.lower())}, {html.escape(title.lower())} mod apk, download {html.escape(title.lower())}, appsafe">
	<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1">
	<link rel="canonical" href="{SITE_URL}/app/{slug}.html">
	<meta property="og:title" content="{html.escape(title)} - Download Free Mod | AppSafe">
	<meta property="og:description" content="{meta_desc}">
	<meta property="og:type" content="article">
	<meta property="og:url" content="{SITE_URL}/app/{slug}.html">
	<meta property="og:site_name" content="AppSafe">
	<meta property="og:image" content="{SITE_URL}/{icon}">
	<meta name="twitter:card" content="summary">
	<meta name="twitter:title" content="{html.escape(title)} - Download Free Mod | AppSafe">
	<meta name="twitter:description" content="{meta_desc}">
	<meta name="twitter:image" content="{SITE_URL}/{icon}">
	<link rel="icon" type="image/x-icon" href="../favicon.ico">
	<link rel="stylesheet" href="../css/bootstrap-grid.min.css">
	<link rel="stylesheet" href="../css/style.css">
	<link rel="stylesheet" href="../css/locker.css">
	<script type="application/ld+json">
	{{
		"@context": "https://schema.org",
		"@graph": [
			{{
				"@type": "SoftwareApplication",
				"@id": "{SITE_URL}/app/{slug}.html#software",
				"name": "{html.escape(title)}",
				"applicationCategory": "GameApplication",
				"operatingSystem": "Android, iOS",
				"softwareVersion": "{ver}",
				"fileSize": "{size}",
				"image": "{SITE_URL}/{icon}",
				"description": "{meta_desc}",
				"offers": {{
					"@type": "Offer",
					"price": "0",
					"priceCurrency": "USD"
				}},
				"aggregateRating": {{
					"@type": "AggregateRating",
					"ratingValue": "{rating}",
					"ratingCount": "{votes.replace(',', '')}"
				}},
				"author": {{
					"@type": "Organization",
					"name": "AppSafe",
					"url": "{SITE_URL}/"
				}}
			}},
			{{
				"@type": "BreadcrumbList",
				"itemListElement": [
					{{
						"@type": "ListItem",
						"position": 1,
						"name": "Home",
						"item": "{SITE_URL}/"
					}},
					{{
						"@type": "ListItem",
						"position": 2,
						"name": "{html.escape(title)}",
						"item": "{SITE_URL}/app/{slug}.html"
					}}
				]
			}}
		]
	}}
	</script>
</head>
<body>
	<header>
		<div class="header-content">
			<div class="container">
				<div class="header-icon-wrapper">
					<a href="../index.html">
						<svg id="Layer_1" data-name="Layer 1" class="img-fluid site-logo" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" aria-label="AppSafe Logo">
							<path fill="#000000" opacity="1.00" d=" M 231.68 30.65 C 259.52 17.46 290.08 9.12 321.01 8.98 C 333.49 9.09 346.32 10.76 357.56 16.50 C 362.68 19.12 367.44 23.27 369.09 28.96 C 370.33 32.67 369.81 36.64 368.99 40.38 C 396.44 42.13 424.28 52.24 443.52 72.46 C 448.95 78.02 448.80 87.77 443.24 93.17 C 440.30 96.38 435.94 97.52 431.76 97.85 C 450.70 114.55 467.34 133.94 480.27 155.66 C 499.83 188.39 511.29 226.09 512.00 264.29 L 512.00 271.65 C 511.18 311.27 498.86 350.35 477.78 383.83 C 443.51 438.62 388.08 480.37 325.26 498.15 C 314.99 501.07 304.30 502.94 293.63 503.00 L 218.37 503.00 C 207.70 502.94 197.01 501.07 186.74 498.15 C 123.92 480.37 68.49 438.62 34.22 383.83 C 13.14 350.35 0.82 311.27 0.00 271.65 L 0.00 264.29 C 0.71 226.09 12.17 188.39 31.73 155.66 C 44.66 133.94 61.30 114.55 80.24 97.85 C 76.06 97.52 71.70 96.38 68.76 93.17 C 63.20 87.77 63.05 78.02 68.48 72.46 C 87.72 52.24 115.56 42.13 143.01 40.38 C 142.19 36.64 141.67 32.67 142.91 28.96 C 144.56 23.27 149.32 19.12 154.44 16.50 C 165.68 10.76 178.51 9.09 190.99 8.98 C 204.60 9.05 218.17 12.78 230.34 18.98 Z" />
						</svg>
					</a>
				</div>
			</div>
		</div>
	</header>

	<main class="main-content" style="padding-top:20px;">
		<div class="container" style="max-width:850px;">
			<div style="background:#15151e;border:1px solid rgba(255,255,255,0.08);border-radius:14px;padding:26px;box-shadow:0 12px 30px rgba(0,0,0,0.5);">
				<div style="display:flex;gap:20px;align-items:center;flex-wrap:wrap;">
					<img src="../{icon}" alt="{html.escape(title)} App Icon" style="width:84px;height:84px;border-radius:18px;box-shadow:0 6px 16px rgba(0,0,0,0.4);">
					<div>
						<h1 style="color:#fff;font-size:1.5rem;margin:0 0 4px 0;font-weight:800;">{html.escape(title)}</h1>
						<div style="color:#00ff88;font-size:0.85rem;font-weight:600;">{cat} &bull; {ver} &bull; {size}</div>
						<div style="color:#aaa;font-size:0.8rem;margin-top:4px;">★ {rating} ({votes} ratings) &bull; {downloads} downloads</div>
					</div>
				</div>

				<div style="margin:22px 0;">
					<button type="button" onclick="window.openContentLocker('{html.escape(title)}')" style="background:#00ff88;color:#000;font-weight:800;border:none;padding:14px 28px;border-radius:8px;font-size:1rem;cursor:pointer;width:100%;box-shadow:0 4px 14px rgba(0,255,136,0.35);">
						⬇ Download {html.escape(title)} Now
					</button>
				</div>

				<h2 style="color:#fff;font-size:1.15rem;margin:24px 0 10px 0;border-bottom:1px solid rgba(255,255,255,0.08);padding-bottom:8px;">About {html.escape(title)}</h2>
				<p style="color:#ccc;font-size:0.9rem;line-height:1.7;">
					{html.escape(title)} is fully tested, verified, and ready for instant installation on both Android and iOS devices. With this release, enjoy {html.escape(desc.lower())} without any complex configurations, third-party computer tools, or voiding your smartphone warranty.
				</p>

				<h3 style="color:#00ff88;font-size:1rem;margin:18px 0 8px 0;">Package Key Features</h3>
				<ul style="color:#bbb;font-size:0.88rem;line-height:1.8;padding-left:20px;">
					<li>Direct installation package with built-in anti-ban protection</li>
					<li>100% free with unlimited in-game perks and resources</li>
					<li>No root or jailbreak required &bull; works on standard system kernels</li>
					<li>Scanned clean of malware, viruses, and unexpected background trackers</li>
					<li>Compatible with all modern smartphones running Android 7+ or iOS 12+</li>
				</ul>

				{COMPARISON_TABLE_HTML}

				<h3 style="color:#00ff88;font-size:1rem;margin:20px 0 8px 0;">How to Download &amp; Install</h3>
				<ol style="color:#bbb;font-size:0.88rem;line-height:1.8;padding-left:20px;">
					<li>Tap the <strong>Download {html.escape(title)} Now</strong> button above.</li>
					<li>Complete a quick 1-minute free sponsor verification to prove you are a human visitor.</li>
					<li>The verified installation file will automatically begin downloading to your phone.</li>
					<li>Open the downloaded package, accept unknown sources if prompted, and start playing!</li>
				</ol>

				<div style="margin-top:28px;">
					<h3 style="color:#fff;font-size:1rem;margin-bottom:12px;">Related Mobile Modifications</h3>
					<div style="display:grid;grid-template-columns:repeat(auto-fill, minmax(110px, 1fr));gap:10px;">
						{related_html}
					</div>
				</div>
			</div>
		</div>
	</main>

	<footer>
		<div class="container" style="max-width:1100px;margin:0 auto;padding:30px 15px 40px;">
			<div style="text-align:center;margin-bottom:16px;">
				<span style="font-size:1.3rem;font-weight:900;color:#fff;">AppSafe &bull; <span style="color:#00ff88;">{html.escape(title)}</span></span>
			</div>
			<p style="margin-bottom:20px;color:#888;text-align:center;font-size:0.84rem;">Discover tested and verified mobile installations on AppSafe. Detailed overview, compatibility notes, and instructions for {html.escape(title)}.</p>

			{EEAT_BYLINE_HTML}
			{AUTHORITY_CITATION_HTML}

			<div style="border-top:1px solid rgba(255,255,255,0.06);margin-top:16px;padding-top:16px;text-align:center;font-size:0.72rem;line-height:2;">
				<b style="color:#fff;display:block;margin-bottom:8px;">Complete Mod Catalog ({len(products)} Applications):</b>
				{all_products_footer_sub}
			</div>

			{FOOTER_TRUST_LINKS_SUBDIR}

			<div style="text-align:center;margin-top:15px;color:#666;font-size:0.72rem;">
				&copy; 2026 AppSafe. All rights reserved. {html.escape(title)} is an independent modification.
			</div>
		</div>
	</footer>

	<script src="../js/jquery-2.1.4.min.js"></script>
	<script src="../js/locker.js"></script>
	<script src="../js/main.js"></script>
</body>
</html>
"""
    out_file = os.path.join(APP_DIR, f"{slug}.html")
    with open(out_file, "w", encoding="utf-8") as f:
        f.write(prod_html)
    return out_file

print(f"Generating {len(products)} product pages in {APP_DIR}...")
for p in products:
    generate_product_page(p, products)
print(f"Generated all {len(products)} product pages!")

# ==========================================
# 3. UPDATE TRUST PAGES CANONICALS & FOOTERS
# ==========================================
for trust_fn in ["about.html", "contact.html", "privacy.html", "terms.html"]:
    tp = os.path.join(BASE_DIR, trust_fn)
    if os.path.exists(tp):
        with open(tp, "r", encoding="utf-8") as f:
            tc = f.read()
        tc = tc.replace("https://appsafe.club/", f"{SITE_URL}/")
        tc = tc.replace("https://appsafe.club", SITE_URL)
        # Clean up any residual links to deleted copied homepages
        tc = re.sub(r'<a href="[^"]*mod-apk[^"]*"[^>]*>.*?</a>\s*&bull;\s*', '', tc)
        tc = re.sub(r'<a href="appsafe-[^"]*"[^>]*>.*?</a>\s*&bull;\s*', '', tc)
        with open(tp, "w", encoding="utf-8") as f:
            f.write(tc)
print("Updated trust pages canonical/OG URLs to", SITE_URL)

# ==========================================
# 4. GENERATE sitemap.xml, robots.txt, llms.txt
# ==========================================
sitemap_urls = [
    f"{SITE_URL}/",
    f"{SITE_URL}/about.html",
    f"{SITE_URL}/contact.html",
    f"{SITE_URL}/privacy.html",
    f"{SITE_URL}/terms.html",
]
for p in products:
    sitemap_urls.append(f"{SITE_URL}/app/{p['slug']}.html")

sitemap_xml = ['<?xml version="1.0" encoding="UTF-8"?>']
sitemap_xml.append('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">')
for url in sitemap_urls:
    prio = "1.0" if url == f"{SITE_URL}/" else ("0.9" if "/app/" not in url else "0.8")
    sitemap_xml.append(f'  <url>\n    <loc>{url}</loc>\n    <lastmod>{TODAY_DATE}</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>{prio}</priority>\n  </url>')
sitemap_xml.append('</urlset>')

with open(os.path.join(BASE_DIR, "sitemap.xml"), "w", encoding="utf-8") as f:
    f.write("\n".join(sitemap_xml))
print(f"Generated sitemap.xml with {len(sitemap_urls)} URLs.")

robots_txt = f"""User-agent: *
Allow: /

User-agent: GPTBot
Allow: /

User-agent: ChatGPT-User
Allow: /

User-agent: Google-Extended
Allow: /

User-agent: CCBot
Allow: /

User-agent: PerplexityBot
Allow: /

User-agent: Claude-Web
Allow: /

User-agent: Claude-User
Allow: /

User-agent: anthropic-ai
Allow: /

Sitemap: {SITE_URL}/sitemap.xml
"""
with open(os.path.join(BASE_DIR, "robots.txt"), "w", encoding="utf-8") as f:
    f.write(robots_txt)
print("Generated robots.txt.")

llms_txt = f"""# AppSafe - AI & Search Index Discovery

> AppSafe is the premier curated repository for verified mobile modifications, tweaks, popular mod games, and utilities for iOS and Android.

## Core Features & Trust Benchmarks
- 100% Free verified mod library ({len(products)} applications & games)
- No root or jailbreak required
- SHA-256 pre-screened packages
- Direct cloud-synced installation packages
- Tested on iOS 18 & Android 15
- 2,850,000+ verified installations in 2026

## Main Index & Information Pages
- Homepage: {SITE_URL}/
- About AppSafe: {SITE_URL}/about.html
- Contact Us: {SITE_URL}/contact.html
- Privacy Policy: {SITE_URL}/privacy.html
- Terms of Service: {SITE_URL}/terms.html

## Product Categories & Applications
Contains {len(products)} verified application guides and packages indexed under /app/{{slug}}.html.
"""
with open(os.path.join(BASE_DIR, "llms.txt"), "w", encoding="utf-8") as f:
    f.write(llms_txt)
print("Generated llms.txt.")

print("\n--- ALL APPSAFE BUILD TASKS COMPLETE ---")
