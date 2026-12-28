# The-D

[the-d.fun](https://the-d.fun/) 使用 [Fuwari](https://github.com/saicaca/fuwari/tree/6d39b0dec41282e7852e23e032998a5789abee28) 和 GitHub Pages。主题许可证见 LICENSE-FUWARI。

## 发布

Enveloppe 以 Fixed 模式将公开笔记推到 main 的 content/posts，附件放入 content/assets。文件名使用 file_name，格式为 YYYY-MM-DD-标题。仅发布 share 为 true 且 draft 不为 true 的文章。仓库中的源文件本身公开可见，请勿上传私密内容。

构建时 scripts/convert.py 在 src/content/posts 生成文章，在 public/media 放置文章引用的附件。正文、属性和本地笔记不会被回写。分类列表的首个非空项作为主分类，其余按顺序追加到 tags 并去重。标题优先使用 title，缺省时移除文件名日期前缀。发布日期依次读取 published、文件名日期、created。缺少有效日期或引用缺失的图片会中止构建。

同名笔记更新时保持 file_name 不变。自动清理已关闭，取消发布时请从仓库移除相应源文件和不再使用的附件。scripts/legacy.json 保存旧站的地址映射。PR 只构建，main 构建成功后发布。

## 本地构建

使用 Node.js 22.23.4 或更高版本的 22.x、pnpm 9.14.4 和 Python 3.13。在已激活的虚拟环境内执行以下命令。

```sh
python3 -m pip install PyYAML==6.0.3
pnpm install --frozen-lockfile
python3 -m unittest discover -s scripts
pnpm build
pnpm preview
```
