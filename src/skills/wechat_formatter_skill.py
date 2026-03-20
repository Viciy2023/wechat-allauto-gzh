import re
import html as html_module
import yaml
from pathlib import Path
from typing import Dict, List, Tuple, Optional, Any

class ThemeLoader:
    """从 YAML 文件加载主题"""
    _cache: Dict[str, dict] = {}
    
    @classmethod
    def load_theme(cls, theme_name: str, themes_dir: str = "./themes") -> dict:
        """加载指定主题，如果不存在则返回默认配置"""
        if theme_name in cls._cache:
            return cls._cache[theme_name]
            
        themes_dir_path = Path(themes_dir)
        if not themes_dir_path.exists():
            # 如果传入的 themes_dir 不存在，尝试使用相对于当前文件的路径
            themes_dir_path = Path(__file__).parent.parent / "themes"
            
        theme_file = themes_dir_path / f"{theme_name}.yaml"
        if not theme_file.exists():
            # 尝试检查是否是一个目录，如果是，则加载该目录下的 default.yaml
            dir_theme_file = themes_dir_path / theme_name / "default.yaml"
            if dir_theme_file.exists():
                theme_file = dir_theme_file
            else:
                print(f"Warning: Theme '{theme_name}' not found. Falling back to default theme.")
                # 提供一个内置的默认主题作为 fallback
                return {
                    "name": "默认主题",
                    "colors": {"primary": "#ec4899"},
                    "body": {"font_size": "15px", "color": "#3f3f46", "line_height": "1.75"},
                    "h1": {"font_size": "22px", "font_weight": "bold", "text_align": "center", "margin": "20px 0"},
                    "h2": {"font_size": "18px", "text_align": "left"},
                    "h3": {"font_size": "16px", "font_weight": "bold", "margin": "16px 0"},
                    "strong": {"font_weight": "bold", "color": "#ec4899"},
                    "code_block": {"background_color": "#f4f4f5", "padding": "16px", "border_radius": "8px"},
                    "code_inline": {"background_color": "#f4f4f5", "color": "#ec4899", "padding": "2px 4px", "border_radius": "4px"},
                    "link": {"color": "#ec4899", "text_decoration": "none"},
                    "blockquote": {"border_left": "4px solid #ec4899", "padding_left": "12px", "color": "#71717a", "background_color": "#fdf2f8", "padding": "12px", "border_radius": "4px"}
                }
                
        with open(theme_file, 'r', encoding='utf-8') as f:
            theme_data = yaml.safe_load(f)
            
        result = {
            'name': theme_data.get('name', '未命名主题'),
            'colors': theme_data.get('colors', {}),
        }
        result.update(theme_data.get('styles', {}))
        cls._cache[theme_name] = result
        return result

class WeChatHTMLConverter:
    """微信公众号 HTML 转换器 (OpenClaw 专项优化版)"""
    
    def __init__(self, theme_name: str = "default", themes_dir: str = "./themes"):
        self.theme_name = theme_name
        self.theme = ThemeLoader.load_theme(theme_name, themes_dir)
        
    def _style_to_str(self, style_dict: dict) -> str:
        if not style_dict:
            return ""
        return "; ".join([f"{k.replace('_', '-')}: {v}" for k, v in style_dict.items() if v])
        
    def escape_html(self, text: str) -> str:
        return html_module.escape(text, quote=False)
        
    def convert(self, markdown_text: str) -> str:
        html_content = markdown_text
        html_content = self._process_code_blocks(html_content)
        html_content = self._process_headings(html_content)
        html_content = self._process_tables(html_content)
        html_content = self._process_images(html_content)
        html_content = self._process_links(html_content)
        html_content = self._process_inline_code(html_content)
        html_content = self._process_emphasis(html_content)
        html_content = self._process_lists(html_content)
        html_content = self._process_blockquotes(html_content)
        html_content = self._process_hr(html_content)
        html_content = self._process_paragraphs(html_content)
        html_content = self._cleanup(html_content)
        return html_content

    def _process_code_blocks(self, text: str) -> str:
        pattern = r'```(\w+)?\n(.*?)```'
        style = self._style_to_str(self.theme.get("code_block", {}))
        
        def replace_code_block(match):
            code = match.group(2)
            code_escaped = self.escape_html(code)
            return f'''<section style="margin: 16px 0; max-width: 100%; box-sizing: border-box;"><pre style="{style}; overflow-x: auto; font-family: 'Courier New', monospace; box-sizing: border-box;"><code style="display: block; white-space: pre; font-size: 13px; line-height: 1.6;">{code_escaped}</code></pre></section>'''
        
        return re.sub(pattern, replace_code_block, text, flags=re.DOTALL)

    def _process_headings(self, text: str) -> str:
        h1_style = self._style_to_str(self.theme.get("h1", {}))
        h3_style = self._style_to_str(self.theme.get("h3", {}))
        
        primary_color = self.theme.get("colors", {}).get("primary", "#ec4899")
        h2_theme_style = self.theme.get("h2", {})
        text_align = h2_theme_style.get("text_align", "left")
        font_size = h2_theme_style.get("font_size", "18px")
        
        h2_container_style = f"margin: 32px 0 16px 0; text-align: {text_align}; line-height: 1.5;"
        h2_inner_style = f"display: inline-block; background-color: {primary_color}; color: #ffffff; padding: 6px 16px; border-radius: 12px; font-size: {font_size}; font-weight: bold; letter-spacing: 1px;"
        
        text = re.sub(r'^# (.+)$', lambda m: f'<h1 style="{h1_style}">{self.escape_html(m.group(1))}</h1>', text, flags=re.MULTILINE)
        text = re.sub(r'^## (.+)$', lambda m: f'<h2 style="{h2_container_style}"><span style="{h2_inner_style}">{self.escape_html(m.group(1))}</span></h2>', text, flags=re.MULTILINE)
        text = re.sub(r'^### (.+)$', lambda m: f'<h3 style="{h3_style}">{self.escape_html(m.group(1))}</h3>', text, flags=re.MULTILINE)
        text = re.sub(r'^#### (.+)$', lambda m: f'<h4 style="{h3_style}">{self.escape_html(m.group(1))}</h4>', text, flags=re.MULTILINE)
        text = re.sub(r'^##### (.+)$', lambda m: f'<h5 style="{h3_style}">{self.escape_html(m.group(1))}</h5>', text, flags=re.MULTILINE)
        text = re.sub(r'^###### (.+)$', lambda m: f'<h6 style="{h3_style}">{self.escape_html(m.group(1))}</h6>', text, flags=re.MULTILINE)
        return text

    def _process_emphasis(self, text: str) -> str:
        strong_style = self._style_to_str(self.theme.get("strong", {}))
        text = re.sub(r'\*\*(.+?)\*\*', lambda m: f'<strong style="{strong_style}">{self.escape_html(m.group(1))}</strong>', text)
        text_color = self.theme.get("body", {}).get("color", "#4a4a4a")
        text = re.sub(r'\*(.+?)\*', lambda m: f'<em style="font-style: italic; color: {text_color};">{self.escape_html(m.group(1))}</em>', text)
        return text

    def _process_inline_code(self, text: str) -> str:
        style = self._style_to_str(self.theme.get("code_inline", {}))
        return re.sub(r'`(.+?)`', lambda m: f'<code style="{style}">{self.escape_html(m.group(1))}</code>', text)

    def _process_links(self, text: str) -> str:
        style = self._style_to_str(self.theme.get("link", {}))
        return re.sub(r'\[([^\]]+)\]\(([^)]+)\)', lambda m: f'<a href="{m.group(2)}" style="{style}">{self.escape_html(m.group(1))}</a>', text)

    def _process_images(self, text: str) -> str:
        img_style = self.theme.get("image", {})
        img_border_radius = img_style.get("border_radius", "8px")
        img_shadow = img_style.get("box_shadow", "none")
        shadow_style = f"box-shadow: {img_shadow};" if img_shadow and img_shadow != "none" else ""
        return re.sub(
            r'!\[([^\]]*)\]\(([^)]+)\)',
            lambda m: f'<p style="text-align: center; margin: 20px 0; padding: 0 16px;"><img src="{m.group(2)}" alt="{self.escape_html(m.group(1))}" style="max-width: 100%; height: auto; display: block; margin: 0 auto; border-radius: {img_border_radius}; {shadow_style}"></p>',
            text
        )

    def _process_lists(self, text: str) -> str:
        lines = text.split('\n')
        result = []
        in_ul = False
        in_ol = False
        
        list_style = self.theme.get("list", {})
        list_style_str = self._style_to_str(list_style)
        line_height = list_style.get("line_height", "1.75")
        text_color = self.theme.get("body", {}).get("color", "#333")
        
        for line in lines:
            ul_match = re.match(r'^[\s]*[-\*] (.+)$', line)
            ol_match = re.match(r'^[\s]*(\d+)\. (.+)$', line)
            
            if ul_match:
                if not in_ul:
                    if in_ol:
                        result.append('</ol>')
                        in_ol = False
                    result.append(f'<ul style="{list_style_str}; list-style-type: disc; padding-left: 24px;">')
                    in_ul = True
                content = ul_match.group(1)
                result.append(f'<li style="margin: 4px 0; line-height: {line_height}; color: {text_color};">{content}</li>')
            elif ol_match:
                if not in_ol:
                    if in_ul:
                        result.append('</ul>')
                        in_ul = False
                    result.append(f'<ol style="{list_style_str}; list-style-type: decimal; padding-left: 24px;">')
                    in_ol = True
                content = ol_match.group(2)
                result.append(f'<li style="margin: 4px 0; line-height: {line_height}; color: {text_color};">{content}</li>')
            else:
                if in_ul:
                    result.append('</ul>')
                    in_ul = False
                if in_ol:
                    result.append('</ol>')
                    in_ol = False
                result.append(line)
                
        if in_ul: result.append('</ul>')
        if in_ol: result.append('</ol>')
        return '\n'.join(result)

    def _process_blockquotes(self, text: str) -> str:
        lines = text.split('\n')
        result = []
        in_quote = False
        quote_content = []
        style = self._style_to_str(self.theme.get("blockquote", {}))
        
        for line in lines:
            quote_match = re.match(r'^[\s]*> (.+)$', line)
            if quote_match:
                if not in_quote:
                    in_quote = True
                    quote_content = []
                quote_content.append(quote_match.group(1))
            else:
                if in_quote:
                    content = '<br>'.join(quote_content)
                    result.append(f'<blockquote style="{style}">{content}</blockquote>')
                    in_quote = False
                    quote_content = []
                result.append(line)
                
        if in_quote:
            content = '<br>'.join(quote_content)
            result.append(f'<blockquote style="{style}">{content}</blockquote>')
        return '\n'.join(result)

    def _process_hr(self, text: str) -> str:
        style = self._style_to_str(self.theme.get("separator", {}))
        return re.sub(r'^[\s]*[-\*_]{3,}[\s]*$', f'<section style="{style}"></section>', text, flags=re.MULTILINE)

    def _process_tables(self, text: str) -> str:
        lines = text.split('\n')
        result = []
        i = 0
        primary_color = self.theme.get("colors", {}).get("primary", "#ec4899")
        
        while i < len(lines):
            line = lines[i].strip()
            if '|' in line and not line.startswith('>'):
                table_lines = []
                while i < len(lines) and '|' in lines[i]:
                    table_lines.append(lines[i].strip())
                    i += 1
                
                if len(table_lines) >= 2:
                    rows = []
                    for row in table_lines:
                        cells = [c.strip() for c in row.split('|')]
                        if cells and cells[0] == '': cells.pop(0)
                        if cells and cells[-1] == '': cells.pop()
                        rows.append(cells)
                    
                    headers = rows[0]
                    content_rows = rows[2:] if len(rows) > 2 else []
                    
                    if headers and content_rows:
                        html_list = []
                        html_list.append('<section style="margin: 16px 0; width: 100%; overflow-x: auto; box-sizing: border-box;">')
                        html_list.append('<table style="width: 100%; border-collapse: collapse; font-size: 14px; text-align: left; color: #333; box-sizing: border-box;">')
                        
                        html_list.append('<thead><tr>')
                        for header in headers:
                            html_list.append(f'<th style="padding: 8px 12px; border: 1px solid #e2e8f0; background-color: {primary_color}15; color: {primary_color}; font-weight: bold;">{self.escape_html(header)}</th>')
                        html_list.append('</tr></thead>')
                        
                        html_list.append('<tbody>')
                        for row in content_rows:
                            html_list.append('<tr>')
                            for cell in row:
                                html_list.append(f'<td style="padding: 8px 12px; border: 1px solid #e2e8f0;">{self.escape_html(cell)}</td>')
                            html_list.append('</tr>')
                        html_list.append('</tbody></table></section>')
                        
                        result.append(''.join(html_list))
                        continue
            
            result.append(lines[i] if i < len(lines) else "")
            i += 1
            
        return '\n'.join(result)

    def _process_paragraphs(self, text: str) -> str:
        lines = text.split('\n')
        result = []
        paragraph = []
        
        body_style = self.theme.get("body", {}).copy()
        body_style["margin"] = "0"
        body_style["padding"] = "0"
        style = self._style_to_str(body_style)
        
        def flush_paragraph():
            nonlocal paragraph
            if paragraph:
                content = ''.join(paragraph)
                if content.strip():
                    result.append(f'<p style="{style}">{content}</p>')
                paragraph = []
        
        consecutive_empty_lines = 0
        
        for line in lines:
            stripped = line.strip()
            is_block_tag = re.match(r'^(</?(h[1-6]|ul|ol|li|blockquote|pre|section|p|div|table|tr|td|th)(>|\s))', stripped)
            
            if is_block_tag:
                flush_paragraph()
                result.append(line)
                consecutive_empty_lines = 0
            elif stripped:
                paragraph.append(stripped)
                consecutive_empty_lines = 0
            else:
                flush_paragraph()
                consecutive_empty_lines += 1
                if consecutive_empty_lines > 1:
                    result.append(f'<p style="{style}"><br></p>')
                    
        flush_paragraph()
        return '\n'.join(result)

    def _cleanup(self, text: str) -> str:
        text = re.sub(r'\n{2,}', '\n', text)
        lines = [line.strip() for line in text.split('\n')]
        text = '\n'.join(lines)
        text = re.sub(r'>[\s\n]+<', '><', text)
        text = text.replace('\n', '')
        return text.strip()

# ==========================================
# OpenClaw Skill 接口定义
# ==========================================

def convert_markdown_to_wechat_html(markdown_content: str, theme_name: str = "default", themes_dir: str = "./themes") -> str:
    """
    [OpenClaw Skill] 将 Markdown 文本转换为微信公众号兼容的 HTML 格式。

    Args:
        markdown_content (str): 需要转换的 Markdown 文本内容。
        theme_name (str): 主题名称，默认 "default"。
        themes_dir (str): 主题 YAML 文件所在的目录路径。

    Returns:
        str: 转换后的微信公众号兼容 HTML 字符串。
    """
    converter = WeChatHTMLConverter(theme_name=theme_name, themes_dir=themes_dir)
    return converter.convert(markdown_content)


def replace_html_image_sources(html_content: str, image_url_mapping: Dict[str, str]) -> str:
    """按映射替换 HTML 中的图片 src。"""
    if not image_url_mapping:
        return html_content

    def replace_src(match):
        src = match.group(1)
        return f'src="{image_url_mapping.get(src, src)}"'

    return re.sub(r'src="([^"]+)"', replace_src, html_content)


def extract_markdown_image_urls(markdown_content: str) -> List[str]:
    """提取 Markdown 中的图片 URL。"""
    return [match.group(2) for match in re.finditer(r'!\[([^\]]*)\]\(([^)]+)\)', markdown_content)]


def prepare_wechat_article_html(markdown_content: str, image_url_mapping: Optional[Dict[str, str]] = None, theme_name: str = "default", themes_dir: str = "./themes") -> Dict[str, Any]:
    """将 Markdown 转换为微信 HTML，并按需替换正文图片 URL。"""
    html_content = convert_markdown_to_wechat_html(markdown_content, theme_name=theme_name, themes_dir=themes_dir)
    final_html = replace_html_image_sources(html_content, image_url_mapping or {})
    return {
        "html": final_html,
        "image_url_mapping": image_url_mapping or {},
        "source_image_urls": extract_markdown_image_urls(markdown_content)
    }


def prepare_wechat_article_payload(title: str, markdown_content: str, thumb_media_id: str, image_url_mapping: Optional[Dict[str, str]] = None, digest: str = "", author: str = "", content_source_url: str = "", need_open_comment: int = 0, only_fans_can_comment: int = 0, theme_name: str = "default", themes_dir: str = "./themes") -> Dict[str, Any]:
    """组装可直接提交 draft.add 的 article payload。"""
    prepared = prepare_wechat_article_html(
        markdown_content,
        image_url_mapping=image_url_mapping,
        theme_name=theme_name,
        themes_dir=themes_dir,
    )
    return {
        "title": title,
        "author": author,
        "digest": digest,
        "content": prepared["html"],
        "content_source_url": content_source_url,
        "thumb_media_id": thumb_media_id,
        "need_open_comment": need_open_comment,
        "only_fans_can_comment": only_fans_can_comment,
    }



def _dedupe_preserve_order(values: List[str]) -> List[str]:
    seen = set()
    result: List[str] = []
    for value in values:
        if not value or value in seen:
            continue
        seen.add(value)
        result.append(value)
    return result



def _normalize_media_list(media_list: Optional[List[Dict[str, Any]]]) -> List[Dict[str, Any]]:
    if not isinstance(media_list, list):
        return []
    return [item for item in media_list if isinstance(item, dict)]



def _string_candidates(*values: Optional[str]) -> List[str]:
    return _dedupe_preserve_order([value.strip() for value in values if isinstance(value, str) and value.strip()])



def _resolve_media_file_path(media_item: Dict[str, Any]) -> Optional[str]:
    for candidate in _string_candidates(
        media_item.get("resolvedPath"),
        media_item.get("localPath"),
    ):
        if Path(candidate).exists() and Path(candidate).is_file():
            return candidate
    return None



def _is_wechat_hosted_image_url(url: str) -> bool:
    return "mmbiz.qpic.cn" in url or "mmbiz.qlogo.cn" in url



def _build_media_source_candidates(media_item: Dict[str, Any]) -> List[str]:
    candidates: List[str] = []
    for raw_value in _string_candidates(
        media_item.get("resolvedPath"),
        media_item.get("localPath"),
        media_item.get("url"),
    ):
        candidates.append(raw_value)
        try:
            candidates.append(Path(raw_value).as_posix())
        except Exception:
            pass
    return _dedupe_preserve_order(candidates)



def _select_cover_media(media_list: List[Dict[str, Any]], cover_image_url: Optional[str] = None) -> Optional[Dict[str, Any]]:
    normalized_cover = cover_image_url.strip() if isinstance(cover_image_url, str) and cover_image_url.strip() else None

    for item in media_list:
        if item.get("placement") == "cover":
            return item

    if normalized_cover:
        for item in media_list:
            if normalized_cover in _build_media_source_candidates(item):
                return item

    return media_list[0] if media_list else None



def _select_inline_media(media_list: List[Dict[str, Any]], cover_media: Optional[Dict[str, Any]]) -> List[Dict[str, Any]]:
    def sort_key(item: Dict[str, Any]) -> tuple:
        ordinal = item.get("ordinal")
        return (ordinal is None, ordinal if isinstance(ordinal, int) else 0)

    return sorted(
        [item for item in media_list if item is not cover_media and item.get("placement") != "cover"],
        key=sort_key,
    )



def _build_image_url_mapping_from_media(
    markdown_content: str,
    media_list: Optional[List[Dict[str, Any]]] = None,
    manager: Any = None,
    allow_unmapped_images: bool = False,
) -> Dict[str, Any]:
    normalized_media_list = _normalize_media_list(media_list)
    source_image_urls = extract_markdown_image_urls(markdown_content)
    mapping: Dict[str, str] = {}
    uploaded_items: List[Dict[str, Any]] = []

    for media_item in _select_inline_media(normalized_media_list, None):
        local_file_path = _resolve_media_file_path(media_item)
        if not local_file_path:
            continue

        upload_result = manager.upload_article_image(local_file_path)
        uploaded_url = upload_result.get("url")
        if not uploaded_url:
            raise ValueError(f"正文图片上传失败: {upload_result}")

        candidate_sources = _build_media_source_candidates(media_item)
        for candidate in candidate_sources:
            mapping[candidate] = uploaded_url

        uploaded_items.append({
            "media": media_item,
            "file_path": local_file_path,
            "upload_result": upload_result,
            "uploaded_url": uploaded_url,
            "source_candidates": candidate_sources,
        })

    unresolved_sources = [
        source for source in source_image_urls
        if source not in mapping and not _is_wechat_hosted_image_url(source)
    ]
    if unresolved_sources and not allow_unmapped_images:
        raise ValueError(f"正文图片缺少可上传映射: {unresolved_sources}")

    return {
        "image_url_mapping": mapping,
        "uploaded_inline_media": uploaded_items,
        "source_image_urls": source_image_urls,
        "unresolved_sources": unresolved_sources,
    }



def prepare_wechat_draft_operation(
    app_id: str,
    app_secret: str,
    title: str,
    markdown_content: str,
    media_list: Optional[List[Dict[str, Any]]] = None,
    cover_image_url: Optional[str] = None,
    media_id: Optional[str] = None,
    index: int = 0,
    thumb_media_id: Optional[str] = None,
    digest: str = "",
    author: str = "",
    content_source_url: str = "",
    need_open_comment: int = 0,
    only_fans_can_comment: int = 0,
    theme_name: str = "default",
    themes_dir: str = "./themes",
    allow_unmapped_images: bool = False,
) -> Dict[str, Any]:
    """将 markdown + mediaList + coverImageUrl 直接编排并执行为 draft.add / draft.update。"""
    try:
        from .wechat_capability_skill import WeChatCapabilityManager
    except ImportError:
        from wechat_capability_skill import WeChatCapabilityManager

    manager = WeChatCapabilityManager(app_id, app_secret)
    normalized_media_list = _normalize_media_list(media_list)
    cover_media = _select_cover_media(normalized_media_list, cover_image_url=cover_image_url)

    image_plan = _build_image_url_mapping_from_media(
        markdown_content,
        media_list=normalized_media_list,
        manager=manager,
        allow_unmapped_images=allow_unmapped_images,
    )

    effective_thumb_media_id = thumb_media_id
    uploaded_cover_result = None
    cover_file_path = _resolve_media_file_path(cover_media) if cover_media else None
    if not effective_thumb_media_id:
        if not cover_file_path:
            raise ValueError("缺少可上传的封面图片，无法生成 thumb_media_id")
        uploaded_cover_result = manager.upload_permanent_material(cover_file_path, 'image')
        effective_thumb_media_id = uploaded_cover_result.get("media_id") or uploaded_cover_result.get("thumb_media_id")
        if not effective_thumb_media_id:
            raise ValueError(f"封面图片上传失败: {uploaded_cover_result}")

    article = prepare_wechat_article_payload(
        title=title,
        markdown_content=markdown_content,
        thumb_media_id=effective_thumb_media_id,
        image_url_mapping=image_plan["image_url_mapping"],
        digest=digest,
        author=author,
        content_source_url=content_source_url,
        need_open_comment=need_open_comment,
        only_fans_can_comment=only_fans_can_comment,
        theme_name=theme_name,
        themes_dir=themes_dir,
    )

    if media_id:
        action = "update"
        request_payload = {
            "media_id": media_id,
            "index": index,
            "articles": article,
        }
        api_result = manager.update_draft(media_id, index, article)
    else:
        action = "add"
        request_payload = {
            "articles": [article],
        }
        api_result = manager.add_draft([article])

    return {
        "action": action,
        "api_result": api_result,
        "request_payload": request_payload,
        "article": article,
        "thumb_media_id": effective_thumb_media_id,
        "cover_media": cover_media,
        "cover_upload": uploaded_cover_result,
        "cover_file_path": cover_file_path,
        "image_url_mapping": image_plan["image_url_mapping"],
        "uploaded_inline_media": image_plan["uploaded_inline_media"],
        "source_image_urls": image_plan["source_image_urls"],
        "unresolved_sources": image_plan["unresolved_sources"],
    }



def execute_wechat_draft_add(
    app_id: str,
    app_secret: str,
    title: str,
    markdown_content: str,
    media_list: Optional[List[Dict[str, Any]]] = None,
    cover_image_url: Optional[str] = None,
    thumb_media_id: Optional[str] = None,
    digest: str = "",
    author: str = "",
    content_source_url: str = "",
    need_open_comment: int = 0,
    only_fans_can_comment: int = 0,
    theme_name: str = "default",
    themes_dir: str = "./themes",
    allow_unmapped_images: bool = False,
) -> Dict[str, Any]:
    """执行 draft.add 发布编排。"""
    return prepare_wechat_draft_operation(
        app_id=app_id,
        app_secret=app_secret,
        title=title,
        markdown_content=markdown_content,
        media_list=media_list,
        cover_image_url=cover_image_url,
        thumb_media_id=thumb_media_id,
        digest=digest,
        author=author,
        content_source_url=content_source_url,
        need_open_comment=need_open_comment,
        only_fans_can_comment=only_fans_can_comment,
        theme_name=theme_name,
        themes_dir=themes_dir,
        allow_unmapped_images=allow_unmapped_images,
    )



def execute_wechat_draft_update(
    app_id: str,
    app_secret: str,
    media_id: str,
    index: int,
    title: str,
    markdown_content: str,
    media_list: Optional[List[Dict[str, Any]]] = None,
    cover_image_url: Optional[str] = None,
    thumb_media_id: Optional[str] = None,
    digest: str = "",
    author: str = "",
    content_source_url: str = "",
    need_open_comment: int = 0,
    only_fans_can_comment: int = 0,
    theme_name: str = "default",
    themes_dir: str = "./themes",
    allow_unmapped_images: bool = False,
) -> Dict[str, Any]:
    """执行 draft.update 发布编排。"""
    return prepare_wechat_draft_operation(
        app_id=app_id,
        app_secret=app_secret,
        title=title,
        markdown_content=markdown_content,
        media_list=media_list,
        cover_image_url=cover_image_url,
        media_id=media_id,
        index=index,
        thumb_media_id=thumb_media_id,
        digest=digest,
        author=author,
        content_source_url=content_source_url,
        need_open_comment=need_open_comment,
        only_fans_can_comment=only_fans_can_comment,
        theme_name=theme_name,
        themes_dir=themes_dir,
        allow_unmapped_images=allow_unmapped_images,
    )

if __name__ == "__main__":
    # 测试用例
    sample_md = '''
## 核心功能介绍
这里是段落测试。
包含**粗体**和*斜体*。

| 参数 | 说明 |
| --- | --- |
| 速度 | 极快 |
| 兼容 | 完美 |

* 列表项1
* 列表项2

```python
print("Hello WeChat!")
```
    '''
    print(convert_markdown_to_wechat_html(sample_md))
