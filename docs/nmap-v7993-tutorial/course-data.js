const COURSE = {
  id: 'nmap-v7993-tutorial',
  label: 'NMAP 7.993',
  title: 'nmap from zero — scanning basics for pentesters',
  theme: {
    accent:  '#39d353',
    accent2: '#58a6ff',
    light:   { accent: '#1a7f37', accent2: '#0969da' },
  },
  modules: [
    {
      id: 'rules-of-engagement',
      section: 'ORIENTATION',
      title: 'Rules of Engagement',
      sub: 'Lab-legal framing, getting nmap installed, and your first authorized scan.',
      content: `
<p>nmap is the first tool you fire on almost every engagement: it turns an IP range into a map of live hosts, open ports, running services and known vulnerabilities. Everything else in your chain — exploitation, credential attacks, post-exploitation — hangs off that map. This course builds the pentester's core nmap workflow from zero: host discovery, port scanning, service/version detection, NSE scripts, and output you can actually reuse.</p>
<p>Before any of that: the legal line. Port scanning someone else's network without permission can be a crime depending on jurisdiction — the <a href="https://nmap.org/book/legal-issues.html">nmap book's own legal chapter</a> opens with exactly this warning. This course assumes <strong>home lab machines and explicitly authorized engagements only</strong>.</p>

<div class="callout warn">
  <div class="c-label">AUTHORIZED TARGETS ONLY</div>
  Scan networks you own, or targets covered by a signed scope document. If you need a live target to practice against, nmap maintains <strong>scanme.nmap.org</strong> exactly for that — the reference guide itself uses it for every demo. Everything else in this course assumes a lab.
</div>

<div class="section-head">Getting nmap</div>
<p>The current release is <strong>nmap 7.993</strong> (released 2026-10-23, per the <a href="https://nmap.org/changelog.html">official changelog</a>), distributed from <a href="https://nmap.org/download.html">nmap.org/download.html</a> as source tarballs, Linux RPMs and a Windows self-installer. On Kali or most pentest distros it is already installed. On a generic distro, the packaged version can lag behind:</p>
<pre><code>sudo apt install nmap
nmap --version</code></pre>
<p>Whatever the number that prints back — that is the version this course's behavior applies to. Distros pin old nmaps all the time, and NSE script sets age fastest.</p>

<div class="callout tip">
  <div class="c-label">VERSION MATTERS</div>
  NSE scripts and version-probe signatures are the fastest-rotating parts of nmap. Before trusting scan output on a real engagement, check <code>nmap --version</code> and the <a href="https://nmap.org/changelog.html">changelog</a> — if your distro ships a stale nmap, build 7.993 from source or take the official RPM.
</div>

<div class="section-head">Root changes everything</div>
<p>nmap behaves differently with privileges. With raw-packet access (root on Linux, admin on Windows with Npcap), it can craft SYN packets and do stealth scans. As an unprivileged user it falls back to the <code>connect()</code> system call — slower, noisier, logged by every service it touches. On Linux, run it with <code>sudo</code>; on Windows, the installer bundles Npcap for exactly this.</p>

<div class="section-head">Your first scan</div>
<pre><code>sudo nmap scanme.nmap.org</code></pre>
<p>Read the output columns: <code>PORT</code>, <code>STATE</code>, <code>SERVICE</code>. You just asked nmap's default behavior — a ping check, then a scan of the 1000 most common TCP ports on the live host. The rest of this course is learning to control each of those phases deliberately.</p>

<div class="callout info">
  <div class="c-label">THE LAB</div>
  The companion target for practice: two VMs on a host-only network — a scanning box (Kali) and a target box (anything with SSH + a web server). Metasploitable 2/3 or a deliberately misconfigured Linux work well. Every command in this course has a home on that /24.
</div>
`
    },
    {
      id: 'host-discovery',
      section: 'HOST DISCOVERY',
      title: 'Host Discovery — Ping Sweeps',
      sub: 'Reducing an IP range to a live host list before wasting scan time on ghosts.',
      content: `
<p>Scanning every port of every address in a /24 is slow, and on a sparse network most of those addresses are dead. Host discovery (the "ping scan") reduces the target set first: probe each address, keep the ones that answer, scan only those. nmap calls the knob <code>-sn</code> — scan, no ports.</p>
<pre><code>sudo nmap -sn 192.168.1.0/24</code></pre>
<p>Output is a host list with nothing scanned. That list is the input to every later phase.</p>

<div class="section-head">What nmap sends by default</div>
<p>With no discovery options given, nmap 7.993 sends four probes per target: an ICMP echo request, a TCP SYN packet to port 443, a TCP ACK packet to port 80, and an ICMP timestamp request — equivalent to <code>-PE -PS443 -PA80 -PP</code>. Two important exceptions from the <a href="https://nmap.org/book/man-host-discovery.html">reference guide</a>:</p>
<ul>
  <li><strong>Local ethernet, IPv4:</strong> ARP is used instead — every local scan is an ARP sweep whether you asked or not.</li>
  <li><strong>Unprivileged users:</strong> no raw packets, so nmap falls back to <code>connect()</code> probes against ports 80 and 443.</li>
</ul>

<div class="section-head">Choosing your own probes</div>
<p>The <code>-P</code> options stack — combine several to slip past firewall rules that drop one type:</p>
<table>
  <tr><th>Flag</th><th>Probe</th><th>Use it when</th></tr>
  <tr><td><code>-PE</code></td><td>ICMP echo</td><td>vanilla reachability check</td></tr>
  <tr><td><code>-PS&lt;port&gt;</code></td><td>TCP SYN</td><td>ICMP is blocked at the edge</td></tr>
  <tr><td><code>-PA&lt;port&gt;</code></td><td>TCP ACK</td><td>SYN gets dropped by a stateless filter</td></tr>
  <tr><td><code>-PU&lt;port&gt;</code></td><td>UDP to a likely-closed port</td><td> provoke an ICMP port-unreachable reply</td></tr>
  <tr><td><code>-PY&lt;port&gt;</code></td><td>SCTP INIT</td><td>telephony/SCTP environments</td></tr>
</table>
<pre><code>sudo nmap -sn -PE -PS22,443 -PA80 10.10.10.0/24</code></pre>

<div class="callout tip">
  <div class="c-label">TARGET SYNTAX</div>
  Everything accepts CIDR (<code>10.10.10.0/24</code>), ranges (<code>10.10.10.1-50</code>), lists (<code>10.10.10.1,2,3</code>) and files (<code>-iL targets.txt</code>). Build the range list once, reuse it for discovery and scanning.
</div>

<div class="section-head">When hosts lie</div>
<p>Host-based firewalls drop pings, so a "dead" answer is ambiguous. Two escapes:</p>
<ul>
  <li><code>-Pn</code> — skip discovery entirely, treat every target as up, scan them all. Finds the quiet hosts, costs you time on dead IPs.</li>
  <li><code>-sL</code> — list scan: print the targets without touching the network at all. Free sanity check that your range math is right.</li>
</ul>

<div class="callout warn">
  <div class="c-label">ON ENGAGEMENTS</div>
  Client-side firewalls increasingly drop all four default probes. Treat <em>no host responding</em> as <em>"verify, then maybe -Pn"</em> — not as an empty network. Blind <code>-Pn</code> over a big range is how scans turn into overnight jobs.
</div>

<div class="section-head">Next</div>
<p>You have a live host list. The next module walks it port by port — what the six port states mean and which scan type reads them.</p>
`
    },
    {
      id: 'port-scanning-basics',
      section: 'EXECUTION',
      title: 'Port Scanning Basics',
      sub: 'The six port states, the scan types that read them, and timing that does not ruin your day.',
      content: `
<p>A port scan answers one question per port: is anything listening, and is something in the way? nmap reports <strong>six states</strong> — memorize these, they are the vocabulary of every output you will ever read:</p>
<table>
  <tr><th>State</th><th>Meaning</th></tr>
  <tr><td><code>open</code></td><td>an application is accepting connections</td></tr>
  <tr><td><code>closed</code></td><td>reachable, but no listener on that port</td></tr>
  <tr><td><code>filtered</code></td><td>a firewall/filter is dropping or rejecting probes — nmap cannot tell if it is open</td></tr>
  <tr><td><code>unfiltered</code></td><td>reachable, but nmap cannot tell open vs closed (from an ACK scan)</td></tr>
  <tr><td><code>open|filtered</code></td><td>no response at all — open and filtered are both possible (typical for UDP)</td></tr>
  <tr><td><code>closed|filtered</code></td><td>seen with IP idle scans — one of the two, cannot split</td></tr>
</table>

<div class="section-head">The scan types you actually use</div>
<ul>
  <li><strong><code>-sS</code> SYN scan</strong> — the default when privileged. Sends a SYN, reads the SYN/ACK (open) or RST (closed), never completes the handshake. Fast, quiet, no service logs.</li>
  <li><strong><code>-sT</code> connect scan</strong> — what you get without root. Full handshake, visible in service logs, reliable everywhere.</li>
  <li><strong><code>-sU</code> UDP scan</strong> — the slow one. Empty UDP replies mean nothing, so nmap waits for ICMP errors. Essential anyway: SNMP, DNS, and a shocking amount of forgotten attack surface live on UDP.</li>
  <li><strong><code>-sA</code> ACK scan</strong> — maps firewall rule-sets. Always reports <code>unfiltered</code> or <code>filtered</code>, never <code>open</code> — it tests the filter, not the listener.</li>
</ul>
<pre><code>sudo nmap -sS 10.10.10.5              # default 1000 TCP ports
sudo nmap -sU --top-ports 20 10.10.10.5   # UDP, top 20 only</code></pre>

<div class="section-head">Choosing ports</div>
<p>Default is the 1000 most common ports — fast, but engagements demand more. <code>-F</code> drops to the top 100 for a quick look; <code>-p 22,80,443</code> names them; <code>-p-</code> is all 65535 (do this once per host, with patience); <code>--open</code> hides the closed ones to de-clutter output.</p>
<pre><code>sudo nmap -p- --open -T4 10.10.10.5</code></pre>

<div class="section-head">Timing without being that guy</div>
<p>The <code>-T</code> flag picks a timing template, <code>-T0</code> (paranoid) through <code>-T5</code> (insane) — per the <a href="https://nmap.org/book/performance-timing-templates.html">performance chapter</a>, <code>-T3</code> is the default and does nothing, <code>-T4</code> caps scan delays at 10 ms and is the book's own recommendation on decent broadband or ethernet, and <code>-T5</code> trades accuracy for speed.</p>
<table>
  <tr><th>Template</th><th>Name</th><th>Behavior</th></tr>
  <tr><td><code>-T3</code></td><td>Normal</td><td>default — balanced</td></tr>
  <tr><td><code>-T4</code></td><td>Aggressive</td><td>fast, keeps accuracy — lab default</td></tr>
  <tr><td><code>-T2</code></td><td>Polite</td><td>slow, gentle — fragile production nets</td></tr>
  <tr><td><code>-T0/-T1</code></td><td>Paranoid/Sneaky</td><td> IDS evasion pace — hours per host</td></tr>
</table>

<div class="callout warn">
  <div class="c-label">SPEED KILLS</div>
  A <code>-p- -T5</code> against a lab full of devices will eat packets and drop results — "open|filtered" soup. On a real network it also lights up every monitoring rule at once. Speed is paid for in accuracy and stealth; spend it on purpose.
</div>

<p>Next: a port list is only a port list. Version detection turns <code>80/tcp open http</code> into <code>Apache httpd 2.4.62</code> — which is what you actually attack.</p>
`
    },
    {
      id: 'service-version-detection',
      section: 'EXECUTION',
      title: 'Service & Version Detection',
      sub: 'Turning open ports into named software and versions — the fact you actually attack.',
      content: `
<p><code>80/tcp open http</code> tells you a web server exists. Exploitation needs <em>which</em> web server, <em>which</em> version. That is what <code>-sV</code> is for: after the port scan, nmap talks to each open port, sends probe strings from its <code>nmap-service-probes</code> database, and matches the responses against thousands of signatures — the <a href="https://nmap.org/book/vscan.html">version detection chapter</a> documents the machinery.</p>
<pre><code>sudo nmap -sV 10.10.10.5
PORT     STATE SERVICE VERSION
22/tcp   open  ssh     OpenSSH 9.6p1 (protocol 2.0)
80/tcp   open  http    Apache httpd 2.4.62
</code></pre>
<p>With version in hand, the next step on an engagement is public CVE research for that exact software — version detection is the bridge from recon to exploit selection.</p>

<div class="section-head">Intensity dials</div>
<p>Version detection tries probes in order of rarity until something matches. You control how deep it digs:</p>
<table>
  <tr><th>Flag</th><th>Effect</th></tr>
  <tr><td><code>-sV</code></td><td>default intensity (7)</td></tr>
  <tr><td><code>--version-light</code></td><td>intensity 2 — fast, for big scans</td></tr>
  <tr><td><code>--version-all</code></td><td>intensity 9 — every probe, for that one stubborn port</td></tr>
</table>

<div class="callout tip">
  <div class="c-label">WORKFLOW</div>
  Big network: <code>-sV --version-light</code> across everything, then re-scan the few odd ports with <code>--version-all</code>. Cheap first, deep only where it pays.
</div>

<div class="section-head">OS detection</div>
<p><code>-O</code> fingerprints the host OS from TCP/IP stack quirks (window sizes, TTL habits, option ordering). It works best with <strong>at least one open and one closed port</strong> visible — per the reference guide, use <code>--osscan-limit</code> to skip hosts where those conditions are not met, and <code>--osscan-guess</code> to force a best guess when confidence is low.</p>
<pre><code>sudo nmap -sV -O --osscan-limit 10.10.10.5</code></pre>

<div class="section-head">The one-flag bundle</div>
<p><code>-A</code> enables <strong>OS detection, version detection, script scanning, and traceroute</strong> at once. It is the "tell me everything about this one host" button:</p>
<pre><code>sudo nmap -A 10.10.10.5</code></pre>

<div class="callout warn">
  <div class="c-label">NOISE BUDGET</div>
  <code>-A</code> runs NSE scripts (next module) — including some intrusive ones — and hammers each open port with probes. Great for a single lab box you own; point it at a thousand production hosts and you have a self-inflicted scanning incident. Scope it like any other attack step.
</div>

<p>Next: the Nmap Scripting Engine — where "version detected" becomes "known vulnerable, and here is the evidence".</p>
`
    },
    {
      id: 'nse-scripts',
      section: 'EXECUTION',
      title: 'NSE Scripts — First Blood',
      sub: 'The Nmap Scripting Engine: categories, script selection, and turning scans into findings.',
      content: `
<p>The Nmap Scripting Engine (NSE) is nmap's built-in Lua scripting layer: hundreds of scripts that run against discovered services and do real work — brute-force checks, vulnerability probes, information enumeration. Version detection says <em>what</em> is running; NSE says <em>what is wrong with it</em>.</p>

<div class="section-head">Categories are your filter</div>
<p>Every script carries category tags, and <code>--script</code> accepts them directly. The defined set, from the <a href="https://nmap.org/book/nse-usage.html">NSE usage chapter</a>: <code>broadcast</code>, <code>brute</code>, <code>default</code>, <code>discovery</code>, <code>dos</code>, <code>exploit</code>, <code>external</code>, <code>fuzzer</code>, <code>intrusive</code>, <code>malware</code>, <code>safe</code>, <code>version</code>, <code>vuln</code>. The practical reading:</p>
<ul>
  <li><strong><code>safe</code></strong> — cannot crash or degrade the target. Your default set on unknowns.</li>
  <li><strong><code>vuln</code></strong> — checks for known vulnerabilities. The pentester's bread and butter.</li>
  <li><strong><code>intrusive</code> / <code>brute</code> / <code>dos</code></strong> — can disrupt, flood, or lock accounts. Authorized targets only, and <em>know</em> you are running them.</li>
</ul>
<pre><code>sudo nmap -sC 10.10.10.5                    # --script default
sudo nmap --script vuln 10.10.10.5
sudo nmap --script 'vuln and safe' 10.10.10.5</code></pre>
<p>Expressions with <code>and</code> / <code>or</code> / <code>not</code> compose categories, names and wildcards: <code>--script 'http-*'</code> runs the whole web family.</p>

<div class="section-head">Script arguments</div>
<p>Scripts take arguments through <code>--script-args</code>:</p>
<pre><code>sudo nmap --script http-title --script-args http.useragent="pentest-lab" 10.10.10.5</code></pre>

<div class="section-head">Housekeeping</div>
<p>Scripts live in <code>scripts/</code> alongside the nmap data files (on Linux distros: <code>/usr/share/nmap/scripts/</code>), indexed by <code>script.db</code>. After adding or removing scripts, rebuild that index:</p>
<pre><code>sudo nmap --script-updatedb</code></pre>

<div class="section-head">A real vuln script</div>
<p>The classic example: <code>smb-vuln-ms17-010</code>, documented at the <a href="https://nmap.org/nsedoc/scripts/smb-vuln-ms17-010.html">NSE docs portal</a>. It probes Windows SMBv1 for the EternalBlue vulnerability — <strong>CVE-2017-0144</strong>, scored <strong>8.8 HIGH (CVSS:3.1, AV:N/AC:L/PR:L/UI:N/S:U/C:H/I:H/A:H)</strong> by NVD, published 2017-03-17 — the bug WannaCry rode worldwide.</p>
<pre><code>sudo nmap -p 445 --script smb-vuln-ms17-010 10.10.10.20</code></pre>
<p>A <code>VULNERABLE</code> line in that output is a ready-made engagement finding: service, host, CVE, and the script as your evidence source.</p>

<div class="callout warn">
  <div class="c-label">TRUST BUT VERIFY</div>
  An NSE script saying <em>vulnerable</em> is a lead, not a finding. Before it goes in a report: verify the CVE yourself against NVD — e.g. the raw record at <a href="https://services.nvd.nist.gov/rest/json/cves/2.0?cveId=CVE-2017-0144">services.nvd.nist.gov</a> — and confirm the version actually in range on the target. Scripts have false positives; reports should not.
</div>

<div class="callout info">
  <div class="c-label">GO DEEPER</div>
  The full script reference with arguments and examples per script: <a href="https://nmap.org/nsedoc/">nmap.org/nsedoc</a>. The <code>dos</code> and <code>brute</code> categories live there too — read before you run.
</div>
`
    },
    {
      id: 'output-and-persistence',
      section: 'REFERENCE',
      title: 'Output That Survives',
      sub: 'File formats, grepable output, resuming scans — recon you can reuse tomorrow.',
      content: `
<p>Scans are slow, so scan output is money. The terminal view is for the moment; files are for the report, the diff next week, and the teammate who asks "what did we find on that box?". nmap writes through the <code>-o*</code> family, per the <a href="https://nmap.org/book/man-output.html">output section</a> of the reference guide:</p>
<table>
  <tr><th>Flag</th><th>Format</th><th>Use</th></tr>
  <tr><td><code>-oN file</code></td><td>normal</td><td>human-readable, what you saw on screen</td></tr>
  <tr><td><code>-oX file</code></td><td>XML</td><td>machine input — tools, diffs, importers</td></tr>
  <tr><td><code>-oG file</code></td><td>grepable</td><td>one line per host — shell pipelines</td></tr>
  <tr><td><code>-oA base</code></td><td>all three at once</td><td>the habit worth forming</td></tr>
</table>
<pre><code>sudo nmap -sV -oA lab-2026-12-09 10.10.10.0/24
# writes lab-2026-12-09.nmap, .xml, .gnmap</code></pre>

<div class="section-head">The grepable workflow</div>
<p><code>.gnmap</code> puts each host on one line — ports and names inlined — so shell tools slice it directly:</p>
<pre><code>grep Up lab-2026-12-09.gnmap        # hosts that are alive
grep 'open/http' lab-2026-12-09.gnmap   # hosts with a web server
awk '{print $2}' lab-2026-12-09.gnmap | grep -v '()' # just IPs</code></pre>
<p>Quick triage during a scan, quick counts for scope validation — this is the format the <a href="https://nmap.org/book/output-formats-grepable-output.html">grepable chapter</a> exists for. (nmap also has a joke <code>-oS</code> "script kiddie" format — you will use it exactly never.)</p>

<div class="section-head">Resuming the overnight scan</div>
<p>Big scan dies at 3 AM — laptop sleeps, VPN drops. If you had <code>-oN</code> or <code>-oX</code> enabled, nmap recorded its progress and <code>--resume</code> continues where it stopped:</p>
<pre><code>sudo nmap --resume lab-2026-12-09.nmap</code></pre>
<p>Only the unscanned portion re-runs. Add <code>--append-output</code> when you re-run into the same files manually so results concatenate instead of clobbering.</p>

<div class="callout tip">
  <div class="c-label">BOTH FLAGS, EVERY TIME</div>
  <code>-v</code> (or <code>-vv</code>) streams hosts and ports as they are found instead of making you wait for the summary, and <code>-oA</code> costs nothing you will notice. Verbosity to watch it, files to keep it, resume to survive it.
</div>

<div class="section-head">Diffing for drift</div>
<p>Re-scan the same range on a later date with the same flags and a new <code>-oA</code> base name, then compare: new host lines, new open ports, changed version strings. Ndiff ships with nmap for exactly this, but plain <code>diff</code> on two <code>.gnmap</code> files already tells you what moved. That is how a recon snapshot becomes a monitoring habit instead of a one-off.</p>

<p>That is the whole core loop: discover, scan, fingerprint, script, save. The last page compresses it into a runbook.</p>
`
    },
    {
      id: 'nmap-runbook',
      section: 'MASTER CHECKLIST',
      title: 'The nmap Runbook',
      sub: 'The whole course compressed into one tickable, exportable checklist.',
      content: `
<p>This is the course compressed: authorize, discover, scan, fingerprint, script, persist. Work top to bottom for a standard lab recon pass — the groups mirror the course phases. Item wording is final: ticks are keyed to the text, so edit sparingly.</p>

<div class="section-head">ORIENTATION</div>
<ul class="checklist">
  <li><input type="checkbox"> Confirm in writing that every target range is yours or authorized before running any nmap command</li>
  <li><input type="checkbox"> Install nmap and verify the version with nmap --version (this course tracks 7.993)</li>
  <li><input type="checkbox"> Run sudo nmap scanme.nmap.org and read the PORT / STATE / SERVICE columns</li>
  <li><input type="checkbox"> Set up the two-VM lab (scanner + target on a host-only /24) for the rest of the runbook</li>
</ul>

<div class="section-head">HOST DISCOVERY</div>
<ul class="checklist">
  <li><input type="checkbox"> Ping-sweep the lab subnet with nmap -sn 10.10.10.0/24 and save the live host list</li>
  <li><input type="checkbox"> Sweep the same range again with -PE -PS443 -PA80 and note which extra probes matter on your net</li>
  <li><input type="checkbox"> Confirm ARP is what nmap actually uses on the local ethernet, and say why</li>
  <li><input type="checkbox"> Prove -Pn finds a host that drops all ping probes (firewall a lab box, then sweep)</li>
  <li><input type="checkbox"> Pre-flight the range with -sL and verify the target math before any packet leaves</li>
</ul>

<div class="section-head">PORT SCANNING</div>
<ul class="checklist">
  <li><input type="checkbox"> Recite all six port states and what each one means, from memory</li>
  <li><input type="checkbox"> SYN-scan a lab host with sudo nmap -sS and label every port open, closed or filtered</li>
  <li><input type="checkbox"> Run the same host as an unprivileged user and explain the connect() fallback</li>
  <li><input type="checkbox"> UDP-scan the top 20 ports with sudo nmap -sU --top-ports 20 and expect open|filtered results</li>
  <li><input type="checkbox"> Full-range scan one host with -p- --open -T4 and compare the runtime to the default 1000 ports</li>
  <li><input type="checkbox"> ACK-scan with -sA and confirm it reports filtered/unfiltered, never open</li>
</ul>

<div class="section-head">VERSION DETECTION</div>
<ul class="checklist">
  <li><input type="checkbox"> Fingerprint one lab host with -sV and record service plus version for every open port</li>
  <li><input type="checkbox"> Compare -sV, --version-light and --version-all on one odd port and note the trade-off</li>
  <li><input type="checkbox"> Add -O --osscan-limit and record the guessed OS with its accuracy details</li>
  <li><input type="checkbox"> Run -A once and name the four things it enabled: OS detection, version detection, scripts, traceroute</li>
  <li><input type="checkbox"> Take one detected version and check it against NVD before believing the CVE headlines</li>
</ul>

<div class="section-head">NSE</div>
<ul class="checklist">
  <li><input type="checkbox"> List the 13 NSE categories and pick the right one for "safe recon" vs "known-vuln checking"</li>
  <li><input type="checkbox"> Run sudo nmap -sC against the lab and read every script's output block</li>
  <li><input type="checkbox"> Run --script vuln against the lab target and collect any VULNERABLE lines as candidate findings</li>
  <li><input type="checkbox"> Exercise a script argument with --script-args (e.g. a custom http.useragent)</li>
  <li><input type="checkbox"> Run sudo nmap --script-updatedb and know when it is needed</li>
</ul>

<div class="section-head">OUTPUT</div>
<ul class="checklist">
  <li><input type="checkbox"> Save a full lab scan with -oA and confirm the .nmap, .xml and .gnmap files exist</li>
  <li><input type="checkbox"> Grep the .gnmap file for live hosts and for every host with http open</li>
  <li><input type="checkbox"> Kill a long scan mid-flight and resume it with --resume</li>
  <li><input type="checkbox"> Re-scan the lab on a different day and diff the two .gnmap files to catch drift</li>
</ul>
`
    },
  ]
};
