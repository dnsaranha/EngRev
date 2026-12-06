import AdmZip from "adm-zip";

const URL_RE = /https?:\/\/[A-Za-z0-9._~:/?#\[\]@!$&'()*+,;=%-]+/gi;
const SECRET_RE =
  /(api[_-]?key|access[_-]?token|client[_-]?secret)[\\"' :=]{1,8}[A-Za-z0-9_./+\-]{12,}/i;

const SCANNABLE_EXTENSIONS = [
  ".dex",
  ".xml",
  ".json",
  ".properties",
  ".txt",
  ".js",
  ".html",
  ".so",
];

export interface Finding {
  severity: "high" | "medium" | "low" | "info";
  title: string;
  evidence: string;
}

export interface AnalysisComponent {
  type: string;
  name: string;
  exported: string | null;
}

export interface AnalysisResult {
  file: string;
  size_bytes: number;
  apktool: {
    success: boolean;
    log: string;
  };
  permissions: string[];
  components: AnalysisComponent[];
  urls: string[];
  findings: Finding[];
  summary: {
    high: number;
    medium: number;
    low: number;
    total: number;
  };
}

export class APKAnalysisError extends Error {
  constructor(message: string) {
    super(message);
    this.name = "APKAnalysisError";
  }
}

export function analyzeApk(apkBuffer: Buffer, fileName: string): AnalysisResult {
  if (
    !fileName.toLowerCase().endsWith(".apk") ||
    apkBuffer.length < 2 ||
    apkBuffer[0] !== 0x50 ||
    apkBuffer[1] !== 0x4b
  ) {
    throw new APKAnalysisError("Informe um APK válido.");
  }

  let zip: AdmZip;
  try {
    zip = new AdmZip(apkBuffer);
  } catch (err) {
    throw new APKAnalysisError(
      err instanceof Error ? err.message : "Arquivo ZIP inválido."
    );
  }

  const urls = new Set<string>();
  const secretFiles: string[] = [];
  const findings: Finding[] = [];

  try {
    const entries = zip.getEntries();
    for (const entry of entries) {
      if (entry.isDirectory) continue;
      const lowerName = entry.entryName.toLowerCase();
      if (!SCANNABLE_EXTENSIONS.some((ext) => lowerName.endsWith(ext))) {
        continue;
      }

      const data = entry.getData();
      const text = data.toString("utf8");

      const matches = text.match(URL_RE);
      if (matches) {
        for (const match of matches) {
          const cleaned = match.replace(/[.,);\]]+$/g, "");
          if (cleaned) {
            urls.add(cleaned);
          }
        }
      }

      if (SECRET_RE.test(text) || data.includes("-----BEGIN PRIVATE KEY-----")) {
        secretFiles.push(entry.entryName);
      }
    }
  } catch (err) {
    throw new APKAnalysisError(
      err instanceof Error ? err.message : "Erro ao inspecionar conteúdo do APK."
    );
  }

  const apktoolOk = false;
  const apktoolLog = "Apktool não instalado; análise ZIP limitada.";

  findings.push({
    severity: "info",
    title: "Manifest binário não decodificado",
    evidence: "Instale Apktool",
  });

  for (const name of secretFiles) {
    findings.push({
      severity: "high",
      title: "Possível segredo embutido",
      evidence: name,
    });
  }

  return {
    file: fileName,
    size_bytes: apkBuffer.length,
    apktool: {
      success: apktoolOk,
      log: apktoolLog,
    },
    permissions: [],
    components: [],
    urls: Array.from(urls).sort(),
    findings,
    summary: {
      high: findings.filter((f) => f.severity === "high").length,
      medium: findings.filter((f) => f.severity === "medium").length,
      low: findings.filter((f) => f.severity === "low").length,
      total: findings.length,
    },
  };
}
