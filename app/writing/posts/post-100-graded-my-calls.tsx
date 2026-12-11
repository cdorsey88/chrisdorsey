import type { ReactNode } from "react";
import type { Post } from "./types";

const A = ({ href, children }: { href: string; children: ReactNode }) => (
  <a href={href} target="_blank" rel="noopener noreferrer">{children}</a>
);

const SCORECARD: [string, string, string][] = [
  ["Cyber Week reports count AI “influence,” not orders an agent placed", "Nov 23", "Right"],
  ["An open-weight model will match Mythos at finding bugs within six months", "May 17", "Right, early"],
  ["SpaceX will push Grok inside Cursor", "Jun 25", "Mostly right"],
  ["Premium publishers keep raising rates while sessions shrink", "Aug 6", "Mostly right"],
  ["The SaaS selloff overshot, but seat repricing is real", "Jun 9", "Mostly right"],
  ["Vendors cut per-token prices while cost per task climbs", "Jul 8", "Mostly right"],
  ["Training-data provenance shows up in security reviews", "Jul 22", "Mostly right*"],
  ["“We have an MCP integration” stops selling", "Jul 30", "Mostly right*"],
  ["OpenAI and Anthropic file weeks apart, then list in the fall", "Jun 1", "Half right"],
  ["Competitors bid on your brand in ChatGPT ads", "May 21", "Half right"],
  ["AI Mode gives travel, local and product their own treatment", "Jul 22", "Half right"],
  ["“Verified human” becomes a priced creator ad attribute", "Jul 22", "Half right"],
  ["Sales tools follow Gong into the cloud marketplaces", "Jul 15", "Half right"],
  ["Alphabet’s top line will be the last place AI Mode shows up", "Jul 23", "Wrong"],
  ["Experian’s marketing arm is the next identity asset for sale", "May 18", "Wrong so far"],
  ["Most US enterprises will never run Kimi K3", "Jul 21", "Leaning wrong"],
  ["Oura’s IPO starts a Fitbit-style decline", "May 22", "Open (IPO shelved)"],
  ["Another TV operating system gets bought", "Jun 29", "Open"],
  ["Academy and Circle K struggle with the ANA standard", "Aug 25", "Open"],
  ["Creator pay becomes a labor fight at Starbucks", "Jun 30", "Open"],
  ["ChatGPT Work loses the mid-market to Microsoft’s bundle", "Jul 13", "Open (no data)"],
  ["GEO vendors sell “decision-grade” before IAB defines it", "Aug 5", "Open"],
];

export const post: Post = {
    slug: "post-100-graded-my-calls",
    title: "I made 48 calls in 99 posts. Here’s how they held up.",
    date: "Dec 11, 2026",
    readTime: "6 min",
    tag: "Sales",
    color: "from-teal-700 to-amber-500",
    tldr: "This is my 100th post. In the first 99 I made about 48 calls specific enough to check, and I’ve graded the ones that have resolved. Sixteen have. Eight were right or mostly right, five were half right and three were wrong or headed that way. The misses follow a pattern. I’m good at spotting where the pressure is building and bad at guessing when it’ll show up in someone’s earnings. If you write about this industry, grade your forecasts in public, the way every seller does at quarter end.",
    content: (
      <div className="prose-content">
        <p>
          I published my first post here on February 11. It was a field guide to selling AI to skeptical buyers. Ninety-eight posts later, I went back through all of them and pulled every sentence where I said something would happen.
        </p>
        <p>
          There were about 48. Some of them are years out. About 22 can be checked today, so I checked them.
        </p>
        <p>
          Sellers get graded like this every quarter. You commit a number, the quarter closes, and the forecast call tells you exactly how good your read was. I’ve sat on that call at every company where I carried a number. People who write predictions for a living mostly skip it. I’d rather not.
        </p>
        <h2>The scorecard</h2>
        <p>
          <strong>Tally of the 16 that resolved:</strong> 2 right, 6 mostly right, 5 half right, 3 wrong or leaning wrong. Six more are still open.
        </p>
        <table className="w-full text-sm mb-6 border-collapse">
          <thead><tr><th className="text-left border-b-2 border-slate-800 py-2 pr-3">The call</th><th className="text-left border-b-2 border-slate-800 py-2 pr-3">When</th><th className="text-left border-b-2 border-slate-800 py-2 pr-3">Grade</th></tr></thead>
          <tbody>
            {SCORECARD.map(([call, when, grade]) => (
              <tr key={call}><td className="border-b border-slate-300 py-2 pr-3 align-top">{call}</td><td className="border-b border-slate-300 py-2 pr-3 align-top whitespace-nowrap">{when}</td><td className="border-b border-slate-300 py-2 pr-3 align-top">{grade}</td></tr>
            ))}
          </tbody>
        </table>
        <p>
          *Already underway when I wrote it. More on that below.
        </p>
        <h2>Where I missed</h2>
        <p>
          On July 23 I wrote that “Alphabet’s top line will be the last place the shift shows up.” It showed up one quarter later. Google Search revenue <A href="https://techcrunch.com/?p=3182884">grew 12% in Q3, down from 17% in Q2</A>, and the stock fell 8% after the print. On the call, Philipp Schindler <A href="https://www.marketingdive.com/news/googles-ai-overhaul-of-search-hits-snags-as-ad-revenue-growth-cools/">pointed to the lower monetization of AI Mode queries</A>{" "}as one reason. I was right that AI Mode would squeeze the keyword auction. I was wrong about how long Alphabet’s revenue would hide it.
        </p>
        <p>
          In May, right after Publicis bought LiveRamp, I wrote that Experian’s marketing services arm was “probably making the next round of phone calls.” Seven months later there’s no sale and no process. Experian <A href="https://digiday.com/media-buying/experian-retires-the-audigent-brand-folding-it-into-experian-marketing-services/">folded Audigent into Experian Marketing Services</A>{" "}instead. It had also <A href="https://www.experianplc.com/newsroom/press-releases/2026/experian-fortifies-identity-and-fraud-capabilities-with-acquisit">bought AtData in February</A>, three months before I wrote the post, so the evidence was sitting there.
        </p>
        <p>
          The third one hurts more because my own reporting graded it. In July I wrote that K3 was a real technical achievement and “most US enterprises will never run it.” My <a href="/writing/databricks-ai-index-enterprises-route-between-models">November 18 post</a>{" "}cites <A href="https://www.databricks.com/blog/introducing-databricks-ai-index-state-enterprise-ai-tokenomics">Databricks data</A>{" "}showing open-weight models from Zhipu, DeepSeek, Moonshot and others went from 7.3% to 30.9% of enterprise tokens. That number isn’t broken out for US companies, so I’m grading it leaning wrong instead of wrong.
        </p>
        <h2>The ones I got</h2>
        <p>
          The newest call resolved last week. On November 23 I wrote that Salesforce would report how much Cyber Week spending AI “influenced” and wouldn’t say how many orders an agent paid for. Its <A href="https://salesforce.com/news/press-releases/2026/12/03/cyber-week-results-2026">December 3 results</A>{" "}put AI and agents behind $77.5 billion of global online sales, a little over the $75.8 billion it forecast, and gave no count of orders an agent completed. Accertify’s Black Friday sample filled in part of the gap: agents <A href="https://www.coindesk.com/business/2026/11/30/ai-shopping-agents-reached-half-of-black-friday-merchants-but-handled-under-1-of-orders">showed up at 55% of retailers and placed well under 1% of purchases</A>.
        </p>
        <p>
          On May 17 I wrote that “black-hat researchers will have access to comparable open-weight models inside six months.” It took less than one. Zhipu <A href="https://www.secureworld.io/industry-news/china-glm-5.2-mythos-vulnerability-detection">released GLM-5.2 on June 13</A>{" "}under an MIT license, and Semgrep’s testing put it <A href="https://semgrep.dev/blog/2026/we-have-mythos-at-home-glm-52-beats-claude-in-our-cyber-benchmarks">ahead of Claude Code at catching a common bug where changing an ID in a web address shows you someone else’s data</A>. Semgrep’s CTO <A href="https://insight.scmagazineuk.com/more-mythos-like-models-are-coming-what-organizations-can-do-now">told SC Media</A>{" "}open-weight models still haven’t caught up on writing working exploits, so I’ll take right with an asterisk.
        </p>
        <p>
          In June I wrote that SpaceX had “every reason to make Grok the default” in Cursor. Cursor’s own help docs now call Grok 4.5 <A href="https://cursor.com/help/models-and-usage/grok-4-5">“Cursor’s flagship model,”</A>{" "}trained with SpaceXAI, and Grok 4.6 and 4.7 followed it there. Composer and outside models are still in the picker, so neutrality has bent without breaking.
        </p>
        <h2>Half right counts as half</h2>
        <p>
          On June 1 I wrote that OpenAI and Anthropic were “about to file S-1s within weeks of each other.” They did. OpenAI <A href="https://www.semafor.com/article/06/08/2026/openai-files-to-go-public-in-major-test-of-ai-investment-boom">filed confidentially one week after Anthropic</A>. I also had OpenAI listing first, in September. Anthropic <A href="https://www.itv.com/news/2026-11-19/anthropic-begins-trading-in-the-biggest-ipo-on-record">priced at $83 and started trading on November 19</A>, and OpenAI pushed its offering to next year. I got the filing right and the listing order wrong.
        </p>
        <p>
          Line the misses up next to the hits and the pattern is plain. When I called where pressure was building, I mostly got it right. When I called the quarter it would hit a P&amp;L, I mostly got it wrong. In a forecast review, the timing is the half that counts. No sales manager cares that you saw a deal coming if it closes next quarter.
        </p>
        <p>
          Two of my “mostly right” grades come with an asterisk. Training-data provenance questions were <A href="https://1up.ai/blog/ai-vendor-questionnaire-example">already showing up in vendor questionnaires</A>{" "}a year before I wrote about them, and analysts were <A href="https://www.techtarget.com/searchdatamanagement/feature/One-year-of-MCP-Support-a-must-for-data-management-vendors">calling MCP support table stakes</A>{" "}in 2025. I called the direction, but both trends had started before I wrote about them.
        </p>
        <p>
          One open call I like anyway. In May I wrote that not every company should go public, with Oura as the example. Oura <A href="https://techcrunch.com/2026/09/29/oura-shelves-its-2-2b-ipo-citing-uncertainty-in-the-market/">launched its IPO in September and shelved it eight days later</A>. There’s no stock to grade, so it stays open, but I’ll take the headline.
        </p>
        <h2>Why July had 27 posts</h2>
        <p>
          I published one post in February, two in April, nine in May, 23 in June and 27 in July. Then 15 in August, nine in September and four in October. In September I went back to carrying a number, and a quota eats the hours that used to go to drafts. November came back to nine.
        </p>
        <h2>What building a business with AI taught me</h2>
        <p>
          The other thing that happened this year didn’t show up in the post count. In August I launched <a href="/writing/how-i-built-campsite-ranger">Campsite Ranger</a>, which emails you when a sold-out Colorado campsite opens for your dates. More than 800 Coloradans use it now. Claude Code wrote most of the code, 337 commits over seven weeks before launch, and almost none of the hard decisions were in those commits.
        </p>
        <p>
          The model will write code all night. It won’t decide which 49 campgrounds to start with out of hundreds, or what an alert should say at 6 a.m. so a groggy camper taps the right link. I was the product manager and the QA team. Every time I hit the spot where the tool stopped and I had to take over, I learned something I now use on sales calls, because technical buyers ask exactly that. What does the model handle, and what does my team still own?
        </p>
        <p>
          Running it turned out to be a different job from building it. A checkout bug on day two let a customer pay and get nothing switched on. Twilio suspended my text alerts on October 20 because the account balance ran out. Then on November 16 Lemon Squeezy, which runs my checkout, said it stops processing payments on March 31, 2027. None of that showed up in a prototype. I ended up building my own referral and affiliate platform instead of buying one, because the options that would survive the move didn’t fit.
        </p>
        <p>
          AI helps me run it too, inside limits I set early. Scheduled agents check system health each morning and draft press pitches, and three days a week one turns the support inbox into a to-do list. None of them sends anything to a customer or a reporter without me reading it first. I also stopped trusting my own status notes in September, after a piece of the system sat undeployed for 16 days while my docs said it was live. Now nothing counts as shipped until the running system says so.
        </p>
        <p>
          AI didn’t sell it, though. For most of September I posted in camping groups and on Reddit, and sign-ups trickled in. Then the Arvada Press and The Colorado Sun ran stories in October, and accounts went from about 300 to more than 500 in a few days. The Sun story opened with a friend who got her family back to camping. The features came halfway down. I wrote the rest of that up in <a href="/writing/campsite-ranger-two-months-after-launch">the two-month post</a>.
        </p>
        <p>
          So when a prospect tells you they’ll just vibe-code your product, believe them about the demo. Ask who owns it in month three, and what happens when one of the vendors under it shuts down. I <a href="/writing/vibe-code-objection-month-three">wrote about month three</a>{" "}on November 23. I’ve also given myself a forecast to grade. On February 28 I look at the real numbers and decide whether Campsite Ranger is a business.
        </p>
        <h2>What I’ll grade next year</h2>
        <p>
          In September I wrote that you should <a href="/writing/costco-velocity-membership-fee-retail-media">watch for the day an ad revenue number shows up on a Costco earnings call</a>. Costco reported its fiscal first quarter on December 10. Retail media made it onto the call this time: CFO Gary Millerchip <A href="https://www.fool.com/earnings/call-transcripts/2026/12/11/costco-cost-q1-2027-earnings-call-transcript/">named it</A>{" "}as one way Costco is getting more out of e-commerce, and an analyst asked whether the special-dividend money should go to advertising instead. There’s still no number, so that call stays open.
        </p>
        <p>
          The other open calls run into 2027. One is a January deadline for someone to pitch awareness ads aimed at shopping agents. The longest is my bet that a tool in your sales or marketing stack changes owners before the end of 2027.
        </p>
        <p>
          If you write about this industry, do what every seller already does at quarter end. Pull your forecasts and grade them where people can see. The next scorecard runs with post 200.
        </p>
      </div>
    ),
    sources: [
      { title: "Salesforce, Cyber Week results (Dec 3, 2026)", url: "https://salesforce.com/news/press-releases/2026/12/03/cyber-week-results-2026" },
      { title: "CoinDesk, AI shopping agents on Black Friday (Nov 30, 2026)", url: "https://www.coindesk.com/business/2026/11/30/ai-shopping-agents-reached-half-of-black-friday-merchants-but-handled-under-1-of-orders" },
      { title: "The Motley Fool, Costco Q1 FY2027 earnings call transcript (Dec 10, 2026)", url: "https://www.fool.com/earnings/call-transcripts/2026/12/11/costco-cost-q1-2027-earnings-call-transcript/" },
      { title: "TechCrunch, Google Q3 2026 search revenue and AI Search ads expansion", url: "https://techcrunch.com/?p=3182884" },
      { title: "Marketing Dive, “Google’s AI overhaul of search hits snags as ad revenue growth cools”", url: "https://www.marketingdive.com/news/googles-ai-overhaul-of-search-hits-snags-as-ad-revenue-growth-cools/" },
      { title: "Digiday, “Experian retires the Audigent brand”", url: "https://digiday.com/media-buying/experian-retires-the-audigent-brand-folding-it-into-experian-marketing-services/" },
      { title: "Experian, AtData acquisition (Feb 23, 2026)", url: "https://www.experianplc.com/newsroom/press-releases/2026/experian-fortifies-identity-and-fraud-capabilities-with-acquisit" },
      { title: "Databricks, AI Index", url: "https://www.databricks.com/blog/introducing-databricks-ai-index-state-enterprise-ai-tokenomics" },
      { title: "SecureWorld, GLM-5.2 and Mythos", url: "https://www.secureworld.io/industry-news/china-glm-5.2-mythos-vulnerability-detection" },
      { title: "Semgrep, “We have Mythos at Home” (Jun 22, 2026)", url: "https://semgrep.dev/blog/2026/we-have-mythos-at-home-glm-52-beats-claude-in-our-cyber-benchmarks" },
      { title: "SC Media, “More Mythos-like models are coming”", url: "https://insight.scmagazineuk.com/more-mythos-like-models-are-coming-what-organizations-can-do-now" },
      { title: "Cursor help, Grok 4.5", url: "https://cursor.com/help/models-and-usage/grok-4-5" },
      { title: "Semafor, OpenAI files to go public (Jun 8, 2026)", url: "https://www.semafor.com/article/06/08/2026/openai-files-to-go-public-in-major-test-of-ai-investment-boom" },
      { title: "ITV, Anthropic begins trading (Nov 19, 2026)", url: "https://www.itv.com/news/2026-11-19/anthropic-begins-trading-in-the-biggest-ipo-on-record" },
      { title: "TechCrunch, Oura shelves its IPO (Sep 29, 2026)", url: "https://techcrunch.com/2026/09/29/oura-shelves-its-2-2b-ipo-citing-uncertainty-in-the-market/" },
      { title: "1up, AI vendor questionnaire example", url: "https://1up.ai/blog/ai-vendor-questionnaire-example" },
      { title: "TechTarget, one year of MCP", url: "https://www.techtarget.com/searchdatamanagement/feature/One-year-of-MCP-Support-a-must-for-data-management-vendors" },
    ],
};
