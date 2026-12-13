import fs from 'node:fs';
import path from 'node:path';
import * as nodeModule from 'node:module';

const REPO_ROOT = process.env.ZIWEI_REPO_ROOT || 'E:\\AI\\02_active-engines\\ziwei-doushu';

// Stub Next.js 'server-only' so patterns.ts can be imported directly under Node/tsx
type HookResult = { url?: string; format?: string; source?: string; shortCircuit?: boolean };
const { registerHooks } = nodeModule as unknown as {
  registerHooks?: (hooks: {
    resolve(specifier: string, context: unknown, next: (s: string, c: unknown) => HookResult): HookResult;
    load(url: string, context: unknown, next: (u: string, c: unknown) => HookResult): HookResult;
  }) => void;
};
if (typeof registerHooks === 'function') {
  const SERVER_ONLY_STUB = 'data:text/javascript,';
  registerHooks({
    resolve(specifier, context, nextResolve) {
      if (specifier === 'server-only') return { url: SERVER_ONLY_STUB, shortCircuit: true };
      return nextResolve(specifier, context);
    },
    load(url, context, nextLoad) {
      if (url === SERVER_ONLY_STUB) return { format: 'commonjs', source: '', shortCircuit: true };
      return nextLoad(url, context);
    },
  });
}

const BRANCHES_ZH = ['子', '丑', '寅', '卯', '辰', '巳', '午', '未', '申', '酉', '戌', '亥'];
const BRANCHES_VI = ['Tý', 'Sửu', 'Dần', 'Mão', 'Thìn', 'Tỵ', 'Ngọ', 'Mùi', 'Thân', 'Dậu', 'Tuất', 'Hợi'];
const STEMS_ZH = ['甲', '乙', '丙', '丁', '戊', '己', '庚', '辛', '壬', '癸'];
const STEMS_VI = ['Giáp', 'Ất', 'Bính', 'Đinh', 'Mậu', 'Kỷ', 'Canh', 'Tân', 'Nhâm', 'Quý'];

function parseArgs(argv: string[]): { cmd: string; flags: Record<string, string | boolean> } {
  const [cmd = 'help', ...rest] = argv;
  const flags: Record<string, string | boolean> = {};
  for (let i = 0; i < rest.length; i++) {
    const arg = rest[i];
    if (arg.startsWith('--')) {
      const key = arg.slice(2);
      const next = rest[i + 1];
      if (!next || next.startsWith('--')) {
        flags[key] = true;
      } else {
        flags[key] = next;
        i++;
      }
    }
  }
  return { cmd, flags };
}

function usage(): void {
  console.log(`Usage:
  ziwei-cli.ts chart --date YYYY-MM-DD (--time HH:MM | --hour 0..11) --gender male|female
                     [--lon <degEast>] [--tz <utcOffsetMinutes>]
                     [--late-zishi next-day|current-day]
                     [--leap split|next-month|prev-month|origin-month]
                     [--school default|QS|XD1|ZZ|XD2]
                     [--year YYYY] [--json]

  ziwei-cli.ts quote --query "<keywords>" [--limit 15]`);
}

async function runChart(flags: Record<string, string | boolean>): Promise<void> {
  const dateStr = String(flags.date || '');
  const genderStr = String(flags.gender || '').toLowerCase();
  const timeStr = flags.time ? String(flags.time) : undefined;
  const hourFlag = flags.hour !== undefined ? Number(flags.hour) : undefined;

  const dateMatch = /^(\d{4})-(\d{1,2})-(\d{1,2})$/.exec(dateStr);
  if (!dateMatch) {
    throw new Error('Missing or invalid --date (expected YYYY-MM-DD)');
  }
  if (genderStr !== 'male' && genderStr !== 'female') {
    throw new Error('Missing or invalid --gender (expected male or female)');
  }

  let year = Number(dateMatch[1]);
  let month = Number(dateMatch[2]);
  let day = Number(dateMatch[3]);

  const algoMod = await import(`file:///${path.join(REPO_ROOT, 'lib/ziwei/algorithm.ts').replace(/\\/g, '/')}`);
  const tstMod = await import(`file:///${path.join(REPO_ROOT, 'lib/ziwei/true-solar-time.ts').replace(/\\/g, '/')}`);
  const patMod = await import(`file:///${path.join(REPO_ROOT, 'lib/ziwei/patterns.ts').replace(/\\/g, '/')}`);
  const yunMod = await import(`file:///${path.join(REPO_ROOT, 'lib/ziwei/yunxian-context.ts').replace(/\\/g, '/')}`);

  const { generateChart, setBrightnessSchool } = algoMod;
  const { calculateTrueSolarTime, resolveZiweiDayOffset, shiftGregorianDate, formatTrueSolarClock, formatSignedMinutes } = tstMod;
  const { detectPatterns } = patMod;
  const { getDaXianIndexForYear, getDaXianStartYear } = yunMod;

  if (flags.school) {
    setBrightnessSchool(String(flags.school));
  }

  let hourBranch: number;
  let solarSummary: Record<string, unknown> | undefined;
  let origInput: { year: number; month: number; day: number; clockHour: number; clockMinute: number } | undefined;

  if (timeStr) {
    const tMatch = /^(\d{1,2}):(\d{1,2})$/.exec(timeStr);
    if (!tMatch) throw new Error('Invalid --time (expected HH:MM)');
    const clockHour = Number(tMatch[1]);
    const clockMinute = Number(tMatch[2]);
    const longitude = flags.lon !== undefined ? Number(flags.lon) : undefined;
    const utcOffsetMinutes = flags.tz !== undefined ? Number(flags.tz) : undefined;
    const lateZishi = (flags['late-zishi'] ? String(flags['late-zishi']) : 'next-day') as
      'next-day' | 'current-day' | 'all-current' | 'day-cur-time-next';

    const solar = calculateTrueSolarTime({
      year,
      month,
      day,
      clockHour,
      clockMinute,
      longitude,
      utcOffsetMinutes,
    });
    const dayOffset = resolveZiweiDayOffset(solar, lateZishi);
    origInput = { year, month, day, clockHour, clockMinute };
    if (dayOffset !== 0) {
      const shifted = shiftGregorianDate({ year, month, day }, dayOffset);
      year = shifted.year;
      month = shifted.month;
      day = shifted.day;
    }
    hourBranch = solar.branch;
    solarSummary = {
      corrected: solar.corrected,
      trueSolarClock: formatTrueSolarClock(solar),
      totalCorrectionMinutes: formatSignedMinutes(solar.totalCorrectionMinutes),
      dayOffset,
      effectiveDate: `${year}-${String(month).padStart(2, '0')}-${String(day).padStart(2, '0')}`,
      hourBranch: `${hourBranch} (${BRANCHES_ZH[hourBranch]} / ${BRANCHES_VI[hourBranch]})`,
    };
  } else if (hourFlag !== undefined && Number.isInteger(hourFlag) && hourFlag >= 0 && hourFlag <= 11) {
    hourBranch = hourFlag;
  } else {
    throw new Error('Provide either --time HH:MM or --hour 0..11');
  }

  const leapMonth = flags.leap ? String(flags.leap) : undefined;
  const chart = generateChart(
    {
      year,
      month,
      day,
      hour: hourBranch,
      gender: genderStr,
      longitude: flags.lon !== undefined ? Number(flags.lon) : undefined,
      origInput,
    },
    leapMonth ? { leapMonth } : undefined,
  );

  const patterns = detectPatterns(chart);
  const targetYear = flags.year !== undefined ? Number(flags.year) : new Date().getFullYear();
  const targetDaXianIdx = getDaXianIndexForYear(chart, targetYear);
  const targetDaXian = targetDaXianIdx >= 0 ? chart.daXians[targetDaXianIdx] : null;
  const targetNominalAge = targetYear - chart.lunarInfo.lunarYear + 1;
  const liunianBranch = ((targetYear - 4) % 12 + 12) % 12;
  const liunianStem = ((targetYear - 4) % 10 + 10) % 10;

  if (flags.json) {
    console.log(JSON.stringify({
      solarSummary,
      chart,
      patterns,
      targetYearInfo: {
        year: targetYear,
        stemBranch: `${STEMS_ZH[liunianStem]}${BRANCHES_ZH[liunianBranch]} (${STEMS_VI[liunianStem]} ${BRANCHES_VI[liunianBranch]})`,
        nominalAge: targetNominalAge,
        daXian: targetDaXian,
        daXianStartYear: targetDaXianIdx >= 0 ? getDaXianStartYear(chart, targetDaXianIdx) : null,
      },
    }, null, 2));
    return;
  }

  // Human-readable Markdown output
  const lines: string[] = [];
  lines.push(`# Lá Số Tử Vi Đẩu Số (紫微斗数命盘)`);
  lines.push('');
  lines.push(`- **Dương lịch lập lá số:** ${year}-${String(month).padStart(2, '0')}-${String(day).padStart(2, '0')} | **Giờ:** ${BRANCHES_ZH[hourBranch]} (${BRANCHES_VI[hourBranch]}, index=${hourBranch})`);
  if (solarSummary) {
    lines.push(`- **Giờ Mặt Trời thực (真太阳时):** ${solarSummary.trueSolarClock} (hiệu chỉnh ${solarSummary.totalCorrectionMinutes} phút, dịch ngày: ${solarSummary.dayOffset})`);
  }
  lines.push(`- **Âm lịch:** Năm ${chart.lunarInfo.lunarYear} (${STEMS_ZH[chart.lunarInfo.yearStem]}${BRANCHES_ZH[chart.lunarInfo.yearBranch]} / ${STEMS_VI[chart.lunarInfo.yearStem]} ${BRANCHES_VI[chart.lunarInfo.yearBranch]}), tháng ${chart.lunarInfo.isLeapMonth ? 'nhuận ' : ''}${chart.lunarInfo.lunarMonth}, ngày ${chart.lunarInfo.lunarDay}`);
  if (chart.lunarInfo.fourPillars) {
    lines.push(`- **Tứ Trụ (Tiết khí):** ${chart.lunarInfo.fourPillars.join(' · ')}`);
  }
  lines.push(`- **Âm Dương / Cục:** ${chart.yinYangGender ?? genderStr} | **Ngũ Hành Cục:** ${chart.wuxingJuName}`);
  lines.push(`- **Mệnh Cung:** ${BRANCHES_ZH[chart.mingGongBranch]} (${BRANCHES_VI[chart.mingGongBranch]}) | **Thân Cung:** ${BRANCHES_ZH[chart.shenGongBranch]} (${BRANCHES_VI[chart.shenGongBranch]}) | **Mệnh Chủ:** ${chart.mingZhu ?? ''} | **Thân Chủ:** ${chart.shenZhu ?? ''}`);
  lines.push('');

  lines.push(`## 12 Cung (十二宫)`);
  lines.push(`| Chi | Can Chi | Cung | Đại Hạn | Chính Tinh (主星) | Phụ / Cát / Sát Tinh |`);
  lines.push(`|---|---|---|---|---|---|`);
  for (const p of chart.palaces) {
    const majors = p.stars
      .filter((s: { type: string }) => s.type === 'major')
      .map((s: { name: string; brightnessRaw?: string; siHua?: string }) =>
        `${s.name}${s.brightnessRaw ? `[${s.brightnessRaw}]` : ''}${s.siHua ? `(化${s.siHua})` : ''}`)
      .join(', ');
    const majorText = majors || (p.borrowedStars?.length ? `(Vô Chính Diệu; mượn ${p.borrowedFromName}: ${p.borrowedStars.join(', ')})` : '(Vô Chính Diệu)');
    const others = p.stars
      .filter((s: { type: string }) => s.type !== 'major')
      .map((s: { name: string; brightnessRaw?: string; siHua?: string; type: string }) =>
        `${s.name}${s.brightnessRaw ? `[${s.brightnessRaw}]` : ''}${s.siHua ? `(化${s.siHua})` : ''}`)
      .join(', ');
    const badges = [p.isMingGong ? '★Mệnh' : '', p.isShenGong ? '●Thân' : '', p.isCurrentDaXian ? '▶ĐH hiện tại' : ''].filter(Boolean).join(' ');
    const dxRange = p.daXianAge ? `${p.daXianAge[0]}–${p.daXianAge[1]}` : '';
    lines.push(`| ${BRANCHES_ZH[p.branch]} (${BRANCHES_VI[p.branch]}) | ${STEMS_ZH[p.stem]}${BRANCHES_ZH[p.branch]} | ${p.name} ${badges} | ${dxRange} | ${majorText} | ${others} |`);
  }
  lines.push('');

  lines.push(`## Cách Cục Phát Hiện (格局 · ${patterns.length})`);
  if (patterns.length === 0) {
    lines.push('- Không phát hiện cách cục đặc biệt nào trong bộ quy tắc chuẩn.');
  } else {
    for (const pat of patterns) {
      const bonus = pat.conditions?.bonus?.length ? ` | Gia phân: ${pat.conditions.bonus.join('; ')}` : '';
      const breaking = pat.conditions?.breaking?.length ? ` | Phá cách: ${pat.conditions.breaking.join('; ')}` : '';
      lines.push(`- **${pat.name}** (${pat.level}) — ${pat.description}${bonus}${breaking}${pat.source ? ` _(${pat.source})_` : ''}`);
    }
  }
  lines.push('');

  lines.push(`## Vận Hạn Năm ${targetYear} (${STEMS_ZH[liunianStem]}${BRANCHES_ZH[liunianBranch]} / ${STEMS_VI[liunianStem]} ${BRANCHES_VI[liunianBranch]} · ${targetNominalAge} tuổi mụ)`);
  if (targetDaXian) {
    const dxPalace = chart.palaces.find((p: { branch: number }) => p.branch === targetDaXian.palaceBranch);
    const dxStemText = targetDaXian.stemName
      ?? (dxPalace ? `${STEMS_ZH[dxPalace.stem]} (${STEMS_VI[dxPalace.stem]})` : '');
    const dxSihua = targetDaXian.siHua
      ? `Lộc:${targetDaXian.siHua.lu}, Quyền:${targetDaXian.siHua.quan}, Khoa:${targetDaXian.siHua.ke}, Kỵ:${targetDaXian.siHua.ji}`
      : '';
    lines.push(`- **Đại Hạn:** ${targetDaXian.startAge}–${targetDaXian.endAge} tuổi tại cung **${targetDaXian.palaceName}** (${BRANCHES_ZH[targetDaXian.palaceBranch]} / ${BRANCHES_VI[targetDaXian.palaceBranch]}${dxStemText ? `, can ${dxStemText}` : ''})${dxSihua ? ` | Tứ Hóa ĐH: ${dxSihua}` : ''}`);
  } else {
    lines.push(`- **Đại Hạn:** Đang ở Đồng Hạn (trước Đại Hạn đầu tiên).`);
  }
  const liunianPalace = chart.palaces.find((p: { branch: number }) => p.branch === liunianBranch);
  if (liunianPalace) {
    lines.push(`- **Lưu Niên Mệnh Cung:** tại cung **${BRANCHES_ZH[liunianBranch]} (${BRANCHES_VI[liunianBranch]})** — trùng cung gốc **${liunianPalace.name}**`);
  }

  console.log(lines.join('\n'));
}

function runQuote(flags: Record<string, string | boolean>): void {
  const query = String(flags.query || '').trim();
  if (!query) throw new Error('Missing --query "<keywords>"');
  const limit = flags.limit !== undefined ? Math.max(1, Number(flags.limit)) : 15;
  const entriesPath = path.join(REPO_ROOT, 'docs', 'tianji-ziwei', 'entries.jsonl');
  if (!fs.existsSync(entriesPath)) {
    throw new Error(`Corpus file not found: ${entriesPath}`);
  }

  const terms = query.toLowerCase().split(/\s+/).filter(Boolean);
  const rawLines = fs.readFileSync(entriesPath, 'utf8').split(/\r?\n/).filter(Boolean);
  const matches: Array<{
    book: string; h2: string; h3: string; quote: string; t_hms: string; bvid: string; part: number; note?: string;
  }> = [];

  for (const line of rawLines) {
    const obj = JSON.parse(line);
    const haystack = `${obj.book ?? ''} ${obj.h2 ?? ''} ${obj.h3 ?? ''} ${obj.quote ?? ''} ${obj.note ?? ''}`.toLowerCase();
    if (terms.every(t => haystack.includes(t))) {
      matches.push(obj);
      if (matches.length >= limit) break;
    }
  }

  console.log(`# Trích dẫn Nghê Hải Hạ 《天纪》 (khớp ${matches.length} kết quả cho "${query}")\n`);
  for (const m of matches) {
    console.log(`- **[${m.h2} · ${m.h3}]** (${m.book}, p${m.part} @ ${m.t_hms}): "${m.quote}"`);
  }
}

async function main(): Promise<void> {
  const { cmd, flags } = parseArgs(process.argv.slice(2));
  if (cmd === 'chart') {
    await runChart(flags);
  } else if (cmd === 'quote') {
    runQuote(flags);
  } else {
    usage();
  }
}

main().catch((err) => {
  console.error(`Error: ${err instanceof Error ? err.message : String(err)}`);
  process.exit(1);
});
