import dotenv from "dotenv";
import fs from "fs/promises";
import path from "path";
import { fileURLToPath } from "url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
dotenv.config({ path: path.join(__dirname, "..", ".env") });

const API_KEY = process.env.API_KEY;
const API_ENDPOINT = process.env.API_ENDPOINT;
const MODEL_NAME = process.env.MODEL_NAME || "doubao-seedream-4-0-250828";
const DEFAULT_SIZE = process.env.DEFAULT_SIZE || "2K";

async function generateImage(prompt, outputPath, filename, customSize = null) {
  console.log(`🎨 生成图片: ${filename}`);

  const size = customSize || DEFAULT_SIZE;
  const isDoubaoAPI = API_ENDPOINT.includes("aihubmix.com");
  const requestBody = isDoubaoAPI
    ? {
        input: {
          prompt: prompt,
          size: size,
          sequential_image_generation: "disabled",
          stream: false,
          response_format: "url",
          watermark: true,
        },
      }
    : {
        model: MODEL_NAME,
        prompt: prompt,
        size: size,
        response_format: "url",
        watermark: false,
        stream: false,
      };

  const response = await fetch(
    API_ENDPOINT + (isDoubaoAPI ? "" : "/images/generations"),
    {
      method: "POST",
      headers: {
        Authorization: `Bearer ${API_KEY}`,
        "Content-Type": "application/json",
      },
      body: JSON.stringify(requestBody),
    },
  );

  const data = await response.json();

  if (!response.ok || data.error) {
    throw new Error(data.error?.message || `HTTP ${response.status}`);
  }

  const imageUrl = isDoubaoAPI ? data.output?.[0]?.url : data.data?.[0]?.url;
  if (!imageUrl) {
    throw new Error("未找到图片 URL");
  }

  const imageResponse = await fetch(imageUrl);
  const buffer = Buffer.from(await imageResponse.arrayBuffer());

  // 确保输出目录存在
  await fs.mkdir(outputPath, { recursive: true });
  const imagePath = path.join(outputPath, `${filename}.png`);
  await fs.writeFile(imagePath, buffer);

  console.log(
    `✅ 已保存: ${imagePath} (${(buffer.length / 1024).toFixed(2)} KB)`,
  );
}

async function generateFromConfig(configPath) {
  const content = await fs.readFile(configPath, "utf-8");
  const jsonMatch = content.match(/```json\n([\s\S]*?)\n```/);
  const config = JSON.parse(jsonMatch ? jsonMatch[1] : content);

  // 获取项目根目录（从 .claude/skills/image-generator/scripts 向上4级）
  const projectRoot = path.join(__dirname, "..", "..", "..", "..");
  // 将相对路径转换为绝对路径
  const absoluteOutputPath = path.isAbsolute(config.outputPath)
    ? config.outputPath
    : path.join(projectRoot, config.outputPath);

  console.log(`📁 输出目录: ${absoluteOutputPath}`);

  for (const img of config.images) {
    try {
      await generateImage(
        img.prompt,
        absoluteOutputPath,
        img.filename,
        img.size,
      );
    } catch (error) {
      console.error(`❌ ${img.filename}: ${error.message}`);
    }
  }
}

const [, , ...args] = process.argv;

if (args[0] === "--config") {
  await generateFromConfig(args[1]);
} else if (args.length === 3) {
  await generateImage(args[0], args[1], args[2]);
} else {
  console.log("用法:");
  console.log("  node generate.js <提示词> <输出目录> <文件名>");
  console.log("  node generate.js --config <配置文件路径>");
  process.exit(1);
}
