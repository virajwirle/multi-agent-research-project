import streamlit as st
import time
import subprocess
import json
import tempfile
import os
from agents import build_reader_agent, build_search_agent, writer_chain, critic_chain

st.set_page_config(
    page_title="ResearchMind · AI Research Agent",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@300;400;500&display=swap');

html, body, [class*="css"] {
    font-family: 'Plus Jakarta Sans', sans-serif;
    color: #ddd6fe;
}
.stApp {
    background: #0d0b1a;
    background-image:
        radial-gradient(ellipse 90% 60% at 15% -5%,  rgba(108,70,220,0.22) 0%, transparent 55%),
        radial-gradient(ellipse 70% 50% at 85% 100%, rgba(70,40,160,0.18) 0%, transparent 55%);
}
#MainMenu, footer, header { visibility: hidden; }

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: rgba(10,8,22,0.98) !important;
    border-right: 1px solid rgba(139,92,246,0.15) !important;
}
[data-testid="stSidebar"] > div:first-child { padding: 1.2rem 0.9rem !important; }

.sb-logo {
    display: flex; align-items: center; gap: 0.65rem;
    padding: 0.3rem 0.6rem 1.2rem;
    border-bottom: 1px solid rgba(139,92,246,0.14);
    margin-bottom: 1rem;
}
.sb-logo-icon {
    width: 32px; height: 32px;
    background: linear-gradient(135deg, #8b5cf6, #6d28d9);
    border-radius: 9px; display: flex; align-items: center;
    justify-content: center; font-size: 1.1rem;
    box-shadow: 0 0 16px rgba(139,92,246,0.5);
}
.sb-logo-text { font-weight: 800; font-size: 1rem; color: #fff; letter-spacing: -0.02em; }

.sb-agents-title {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.58rem; letter-spacing: 0.22em; text-transform: uppercase;
    color: #6d5fa0; padding: 0.3rem 0.6rem 0.6rem;
}
.sb-agent {
    display: flex; align-items: center; gap: 0.65rem;
    padding: 0.6rem 0.7rem; border-radius: 9px; margin-bottom: 0.15rem;
    transition: background 0.2s;
}
.sb-agent.running { background: rgba(139,92,246,0.14); }
.sb-agent.done    { background: rgba(34,197,94,0.09); }

.sb-dot { width: 9px; height: 9px; border-radius: 50%; flex-shrink: 0; }
.sb-dot.waiting { background: #2a2048; }
.sb-dot.running { background: #8b5cf6; box-shadow: 0 0 10px rgba(139,92,246,1); }
.sb-dot.done    { background: #22c55e; box-shadow: 0 0 8px rgba(34,197,94,0.8); }

.sb-agent-name { font-size: 0.82rem; flex: 1; }
.sb-agent.waiting .sb-agent-name { color: #4e4272; }
.sb-agent.running .sb-agent-name { color: #c4b5fd; font-weight: 600; }
.sb-agent.done    .sb-agent-name { color: #86efac; }

.sb-badge { font-family: 'JetBrains Mono', monospace; font-size: 0.6rem; letter-spacing: 0.04em; }
.sb-agent.waiting .sb-badge { color: #2a2048; }
.sb-agent.running .sb-badge { color: #a78bfa; }
.sb-agent.done    .sb-badge { color: #4ade80; }

/* ── Main ── */
.block-container { padding: 1.5rem 2.2rem 3rem !important; max-width: 1080px !important; }

/* Markdown body text colours — bright enough to read */
.stMarkdown p, .stMarkdown li, .stMarkdown td { color: #e2d9f3 !important; }
.stMarkdown h1, .stMarkdown h2, .stMarkdown h3,
.stMarkdown h4, .stMarkdown h5, .stMarkdown h6 { color: #f5f0ff !important; }
.stMarkdown strong { color: #f0e6ff !important; font-weight: 700 !important; }
.stMarkdown a { color: #c4b5fd !important; }
.stMarkdown code { color: #f0abfc !important; background: rgba(139,92,246,0.15) !important; border-radius: 4px; padding: 0.1em 0.35em; }
.stMarkdown blockquote { border-left: 3px solid rgba(139,92,246,0.5) !important; color: #c4b5fd !important; }
.stMarkdown em { color: #d8b4fe !important; }

/* Hero */
.rm-hero {
    background: linear-gradient(130deg, rgba(109,40,217,0.38) 0%, rgba(55,20,110,0.22) 55%, rgba(15,10,35,0.35) 100%);
    border: 1px solid rgba(139,92,246,0.28); border-radius: 18px;
    padding: 2rem 2.5rem; margin-bottom: 1.8rem; position: relative; overflow: hidden;
}
.rm-hero::after {
    content: ''; position: absolute; top: -30%; right: -5%;
    width: 300px; height: 300px;
    background: radial-gradient(circle, rgba(139,92,246,0.13) 0%, transparent 70%);
    pointer-events: none;
}
.rm-hero-tag {
    display: inline-flex; align-items: center;
    background: rgba(139,92,246,0.2); border: 1px solid rgba(139,92,246,0.38);
    color: #c4b5fd; font-family: 'JetBrains Mono', monospace;
    font-size: 0.62rem; letter-spacing: 0.15em;
    padding: 0.2rem 0.75rem; border-radius: 20px; margin-bottom: 0.85rem;
}
.rm-hero-title {
    font-size: clamp(1.5rem, 3vw, 2.2rem); font-weight: 800;
    letter-spacing: -0.04em; line-height: 1.1; color: #fff; margin-bottom: 0.55rem;
}
.rm-hero-sub { font-size: 0.88rem; color: #b8a8d8; line-height: 1.65; max-width: 490px; }

/* Input */
.stTextInput > div > div > input {
    background: rgba(139,92,246,0.07) !important;
    border: 1px solid rgba(139,92,246,0.3) !important;
    border-radius: 10px !important; color: #f0ebff !important;
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    font-size: 0.95rem !important; padding: 0.78rem 1.1rem !important;
}
.stTextInput > div > div > input:focus {
    border-color: #8b5cf6 !important;
    box-shadow: 0 0 0 3px rgba(139,92,246,0.18) !important;
}
/* Placeholder — clearly visible lavender */
.stTextInput > div > div > input::placeholder { color: #9d8ec0 !important; opacity: 1 !important; }
.stTextInput > label {
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 0.62rem !important; letter-spacing: 0.2em !important;
    text-transform: uppercase !important; color: #a78bfa !important; font-weight: 500 !important;
}

/* Buttons */
.stButton > button {
    background: linear-gradient(135deg, #7c3aed 0%, #5b21b6 100%) !important;
    color: #fff !important; font-family: 'Plus Jakarta Sans', sans-serif !important;
    font-weight: 700 !important; font-size: 0.9rem !important; border: none !important;
    border-radius: 10px !important; padding: 0.72rem 1.5rem !important;
    box-shadow: 0 4px 20px rgba(109,40,217,0.4) !important;
    transition: transform 0.15s, box-shadow 0.15s !important; white-space: nowrap !important;
}
.stButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 28px rgba(109,40,217,0.55) !important;
}

/* Chips */
.rm-chips { display: flex; gap: 0.5rem; flex-wrap: wrap; margin-bottom: 1.8rem; }
.rm-chip {
    background: rgba(139,92,246,0.06); border: 1px solid rgba(139,92,246,0.15);
    border-radius: 20px; padding: 0.28rem 0.85rem; font-size: 0.75rem; color: #9d8ec0;
}
.rm-chip.active {
    background: rgba(139,92,246,0.16); border-color: rgba(139,92,246,0.4); color: #c4b5fd;
}

/* Cards grid */
.rm-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(230px,1fr)); gap: 1rem; margin-bottom: 1.8rem; }
.rm-card {
    background: rgba(139,92,246,0.05); border: 1px solid rgba(139,92,246,0.1);
    border-radius: 13px; padding: 1.2rem 1.4rem; transition: border-color 0.2s, transform 0.2s;
}
.rm-card:hover { border-color: rgba(139,92,246,0.3); transform: translateY(-2px); }
.rm-card-tag { font-family:'JetBrains Mono',monospace; font-size:0.58rem; letter-spacing:0.18em; color:#4ade80; text-transform:uppercase; margin-bottom:0.4rem; }
.rm-card-title { font-size:0.88rem; font-weight:600; color:#e9d5ff; margin-bottom:0.35rem; }
.rm-card-body { font-size:0.76rem; color:#9d8ec0; line-height:1.55; display:-webkit-box; -webkit-line-clamp:3; -webkit-box-orient:vertical; overflow:hidden; }

/* Report / critic */
.rm-report-wrap {
    background: rgba(139,92,246,0.04); border: 1px solid rgba(139,92,246,0.2);
    border-radius: 16px; padding: 2rem 2.4rem; margin-bottom: 1.5rem;
}
.rm-critic-wrap {
    background: rgba(34,197,94,0.04); border: 1px solid rgba(34,197,94,0.15);
    border-radius: 16px; padding: 2rem 2.4rem; margin-bottom: 1.5rem;
}
.rm-panel-label {
    font-family:'JetBrains Mono',monospace; font-size:0.62rem; letter-spacing:0.2em;
    text-transform:uppercase; margin-bottom:1rem; padding-bottom:0.7rem;
}
.rm-panel-label.purple { color:#a78bfa; border-bottom:1px solid rgba(139,92,246,0.16); }
.rm-panel-label.green  { color:#4ade80; border-bottom:1px solid rgba(34,197,94,0.14); }

/* Download */
.stDownloadButton > button {
    background: rgba(139,92,246,0.1) !important; color: #c4b5fd !important;
    border: 1px solid rgba(139,92,246,0.3) !important; border-radius: 8px !important;
    font-size: 0.8rem !important; font-weight: 600 !important;
    padding: 0.48rem 1.1rem !important; box-shadow: none !important;
}
.stDownloadButton > button:hover { background: rgba(139,92,246,0.2) !important; transform: none !important; }

.rm-divider { height:1px; background:linear-gradient(90deg,transparent,rgba(139,92,246,0.25),transparent); margin:1.5rem 0; }
.rm-section-title { font-size:0.95rem; font-weight:700; color:#e9d5ff; letter-spacing:-0.02em; margin-bottom:1rem; }
.stSpinner > div { color: #8b5cf6 !important; }
details > summary { font-family:'JetBrains Mono',monospace !important; font-size:0.7rem !important; color:#9d8ec0 !important; }
</style>
""", unsafe_allow_html=True)


# ── Download helpers ──────────────────────────────────────────────────────────

def make_docx(text: str) -> bytes:
    """Convert markdown to a professional Word document using docx npm library."""
    try:
        import tempfile, subprocess, os, re

        # Build JS script that uses the docx npm library
        js_script = r"""
const { Document, Packer, Paragraph, TextRun, HeadingLevel, AlignmentType,
        LevelFormat, BorderStyle, ShadingType, WidthType, PageNumber } = require('docx');
const fs = require('fs');

const markdownText = fs.readFileSync('/tmp/rm_input.md', 'utf8');
const lines = markdownText.split('\n');

// Numbering config for bullet lists
const numberingConfig = {
  config: [
    {
      reference: "bullets",
      levels: [{
        level: 0, format: LevelFormat.BULLET, text: "•",
        alignment: AlignmentType.LEFT,
        style: { paragraph: { indent: { left: 720, hanging: 360 } } }
      }]
    },
    {
      reference: "numbers",
      levels: [{
        level: 0, format: LevelFormat.DECIMAL, text: "%1.",
        alignment: AlignmentType.LEFT,
        style: { paragraph: { indent: { left: 720, hanging: 360 } } }
      }]
    }
  ]
};

// Parse inline bold/italic
function parseInline(raw) {
  const runs = [];
  const regex = /(\*\*\*(.+?)\*\*\*|\*\*(.+?)\*\*|\*(.+?)\*|`(.+?)`|(.+?))/gs;
  let m;
  while ((m = regex.exec(raw)) !== null) {
    if (!m[0]) break;
    if (m[1] && m[2]) runs.push(new TextRun({ text: m[2], bold: true, italics: true, font: "Calibri", size: 22 }));
    else if (m[1] && m[3]) runs.push(new TextRun({ text: m[3], bold: true, font: "Calibri", size: 22, color: "1a0640" }));
    else if (m[1] && m[4]) runs.push(new TextRun({ text: m[4], italics: true, font: "Calibri", size: 22 }));
    else if (m[1] && m[5]) runs.push(new TextRun({ text: m[5], font: "Courier New", size: 20, color: "6d28d9" }));
    else if (m[6]) runs.push(new TextRun({ text: m[6], font: "Calibri", size: 22 }));
  }
  return runs.length ? runs : [new TextRun({ text: raw, font: "Calibri", size: 22 })];
}

const children = [];

for (const rawLine of lines) {
  const line = rawLine.trimEnd();

  if (line.startsWith('### ')) {
    children.push(new Paragraph({
      heading: HeadingLevel.HEADING_3,
      children: [new TextRun({ text: line.slice(4), bold: true, font: "Calibri", size: 26, color: "5b21b6" })],
      spacing: { before: 200, after: 80 }
    }));
  } else if (line.startsWith('## ')) {
    children.push(new Paragraph({
      heading: HeadingLevel.HEADING_2,
      children: [new TextRun({ text: line.slice(3), bold: true, font: "Calibri", size: 30, color: "4c1d95" })],
      spacing: { before: 280, after: 120 },
      border: { bottom: { style: BorderStyle.SINGLE, size: 4, color: "7c3aed", space: 6 } }
    }));
  } else if (line.startsWith('# ')) {
    children.push(new Paragraph({
      heading: HeadingLevel.HEADING_1,
      children: [new TextRun({ text: line.slice(2), bold: true, font: "Calibri", size: 36, color: "3b0764" })],
      spacing: { before: 360, after: 180 },
      border: { bottom: { style: BorderStyle.SINGLE, size: 8, color: "6d28d9", space: 8 } }
    }));
  } else if (/^[-*•] /.test(line)) {
    children.push(new Paragraph({
      numbering: { reference: "bullets", level: 0 },
      children: parseInline(line.slice(2)),
      spacing: { before: 40, after: 40 }
    }));
  } else if (/^\d+\. /.test(line)) {
    children.push(new Paragraph({
      numbering: { reference: "numbers", level: 0 },
      children: parseInline(line.replace(/^\d+\. /, '')),
      spacing: { before: 40, after: 40 }
    }));
  } else if (line.startsWith('> ')) {
    children.push(new Paragraph({
      children: [new TextRun({ text: line.slice(2), italics: true, font: "Calibri", size: 22, color: "6d28d9" })],
      indent: { left: 720 },
      border: { left: { style: BorderStyle.SINGLE, size: 12, color: "8b5cf6", space: 12 } },
      spacing: { before: 80, after: 80 }
    }));
  } else if (line === '' || line === '---') {
    children.push(new Paragraph({ children: [new TextRun("")], spacing: { before: 80, after: 80 } }));
  } else {
    children.push(new Paragraph({
      children: parseInline(line),
      spacing: { before: 60, after: 60 }
    }));
  }
}

const doc = new Document({
  numbering: numberingConfig,
  styles: {
    default: {
      document: { run: { font: "Calibri", size: 22, color: "1a1a2e" } }
    },
    paragraphStyles: [
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { size: 36, bold: true, font: "Calibri", color: "3b0764" },
        paragraph: { spacing: { before: 360, after: 180 }, outlineLevel: 0 } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { size: 30, bold: true, font: "Calibri", color: "4c1d95" },
        paragraph: { spacing: { before: 280, after: 120 }, outlineLevel: 1 } },
      { id: "Heading3", name: "Heading 3", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { size: 26, bold: true, font: "Calibri", color: "5b21b6" },
        paragraph: { spacing: { before: 200, after: 80 }, outlineLevel: 2 } },
    ]
  },
  sections: [{
    properties: {
      page: {
        size: { width: 12240, height: 15840 },
        margin: { top: 1440, right: 1440, bottom: 1440, left: 1728 }
      }
    },
    children
  }]
});

Packer.toBuffer(doc).then(buf => {
  fs.writeFileSync('/tmp/rm_output.docx', buf);
  console.log('done');
}).catch(e => { console.error(e); process.exit(1); });
"""

        # Write input markdown
        with open('/tmp/rm_input.md', 'w', encoding='utf-8') as f:
            f.write(text)

        # Write JS script
        with open('/tmp/rm_docx.js', 'w', encoding='utf-8') as f:
            f.write(js_script)

        result = subprocess.run(
            ['node', '/tmp/rm_docx.js'],
            capture_output=True, text=True, timeout=30
        )

        if result.returncode == 0 and os.path.exists('/tmp/rm_output.docx'):
            with open('/tmp/rm_output.docx', 'rb') as f:
                return f.read()
        else:
            raise RuntimeError(result.stderr)

    except Exception as e:
        # Fallback: basic python-docx
        try:
            from docx import Document as PDoc
            from docx.shared import Pt, RGBColor, Inches
            import io, re
            doc = PDoc()
            for section in doc.sections:
                section.top_margin = section.bottom_margin = Inches(1)
                section.left_margin = section.right_margin = Inches(1.2)
            for line in text.split('\n'):
                line = line.rstrip()
                if line.startswith('### '): doc.add_heading(line[4:], 3)
                elif line.startswith('## '): doc.add_heading(line[3:], 2)
                elif line.startswith('# '): doc.add_heading(line[2:], 1)
                elif line.startswith(('- ', '* ')): doc.add_paragraph(line[2:], style='List Bullet')
                else: doc.add_paragraph(line)
            buf = io.BytesIO(); doc.save(buf); return buf.getvalue()
        except:
            return text.encode()


def make_pdf(text: str) -> bytes:
    """Convert markdown to a beautiful PDF with purple theme."""
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import cm
        from reportlab.lib.colors import HexColor, white
        from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer,
                                         HRFlowable, ListFlowable, ListItem,
                                         KeepTogether)
        from reportlab.lib.enums import TA_LEFT, TA_JUSTIFY
        import io, re

        buf = io.BytesIO()
        doc = SimpleDocTemplate(
            buf, pagesize=A4,
            leftMargin=3.0*cm, rightMargin=3.0*cm,
            topMargin=2.8*cm, bottomMargin=2.8*cm,
            title="Research Report"
        )

        # Purple-themed colour palette
        PUR_DEEP   = HexColor('#2e1065')
        PUR_DARK   = HexColor('#4c1d95')
        PUR_MID    = HexColor('#6d28d9')
        PUR_LIGHT  = HexColor('#8b5cf6')
        PUR_PALE   = HexColor('#a78bfa')
        BODY_DARK  = HexColor('#1e1b2e')
        BODY_MID   = HexColor('#3b3455')
        MUTED      = HexColor('#6b5fa0')
        ACCENT_GRN = HexColor('#22c55e')
        BG_SUBTLE  = HexColor('#f5f0ff')

        styles = getSampleStyleSheet()

        h1 = ParagraphStyle('H1',
            fontSize=22, textColor=PUR_DEEP, spaceAfter=12, spaceBefore=22,
            fontName='Helvetica-Bold', leading=28, borderPadding=(0,0,6,0))
        h2 = ParagraphStyle('H2',
            fontSize=16, textColor=PUR_DARK, spaceAfter=8, spaceBefore=16,
            fontName='Helvetica-Bold', leading=21)
        h3 = ParagraphStyle('H3',
            fontSize=13, textColor=PUR_MID, spaceAfter=5, spaceBefore=11,
            fontName='Helvetica-BoldOblique', leading=17)
        body = ParagraphStyle('Body',
            fontSize=10.5, textColor=BODY_DARK, spaceAfter=5, leading=17,
            fontName='Helvetica', alignment=TA_JUSTIFY)
        bullet_p = ParagraphStyle('Bullet',
            fontSize=10.5, textColor=BODY_MID, spaceAfter=3, spaceBefore=2,
            leading=16, fontName='Helvetica', leftIndent=14)
        quote_p = ParagraphStyle('Quote',
            fontSize=10.5, textColor=MUTED, spaceAfter=6, leading=16,
            fontName='Helvetica-Oblique', leftIndent=24, rightIndent=12)

        story = []
        bullet_buf = []

        def safe_para(raw, style):
            s = raw.replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
            s = re.sub(r'\*\*\*(.*?)\*\*\*', r'<b><i>\1</i></b>', s)
            s = re.sub(r'\*\*(.*?)\*\*',     r'<b>\1</b>', s)
            s = re.sub(r'\*(.*?)\*',          r'<i>\1</i>', s)
            s = re.sub(r'`(.*?)`',            r'<font name="Courier" size="9">\1</font>', s)
            try:    return Paragraph(s, style)
            except: return Paragraph(raw[:200], style)

        def flush_bullets():
            if bullet_buf:
                items = [ListItem(safe_para(b, bullet_p), leftIndent=22, value='•') for b in bullet_buf]
                story.append(ListFlowable(items, bulletType='bullet',
                                          bulletColor=PUR_LIGHT, leftIndent=12,
                                          bulletFontSize=10, bulletOffsetY=-1))
                story.append(Spacer(1, 0.2*cm))
                bullet_buf.clear()

        for line in text.split('\n'):
            line = line.rstrip()

            if line.startswith('# '):
                flush_bullets()
                story.append(Spacer(1, 0.4*cm))
                story.append(safe_para(line[2:], h1))
                story.append(HRFlowable(width='100%', thickness=2,
                                        color=PUR_MID, spaceAfter=8, spaceBefore=2))

            elif line.startswith('## '):
                flush_bullets()
                story.append(Spacer(1, 0.25*cm))
                story.append(safe_para(line[3:], h2))
                story.append(HRFlowable(width='60%', thickness=0.8,
                                        color=PUR_PALE, spaceAfter=5, spaceBefore=1))

            elif line.startswith('### '):
                flush_bullets()
                story.append(safe_para(line[4:], h3))

            elif re.match(r'^[-*•] ', line):
                bullet_buf.append(line[2:])

            elif re.match(r'^\d+\. ', line):
                flush_bullets()
                story.append(safe_para(re.sub(r'^\d+\. ', '', line), bullet_p))

            elif line.startswith('> '):
                flush_bullets()
                story.append(safe_para(line[2:], quote_p))

            elif line in ('', '---'):
                flush_bullets()
                story.append(Spacer(1, 0.2*cm))
                if line == '---':
                    story.append(HRFlowable(width='100%', thickness=0.4,
                                            color=HexColor('#d8b4fe'), spaceAfter=4))
            else:
                flush_bullets()
                story.append(safe_para(line, body))

        flush_bullets()
        doc.build(story)
        return buf.getvalue()

    except Exception as e:
        return text.encode()


# ── Strip leading markdown heading/intro artefacts from writer output ─────────
def clean_writer_output(text: str) -> str:
    """Remove stray leading heading lines like '# Introduction' that appear before
    the real content, and any lone '# Comprehensive Research Report: …' title line
    that duplicates the hero heading already shown in the UI."""
    if not text:
        return text
    lines = text.split('\n')
    # Drop consecutive leading lines that are either blank or pure h1/h2 headings
    # with generic titles (Introduction, Overview, Contents, etc.)
    skip_titles = {'introduction', 'overview', 'table of contents', 'contents',
                   'executive summary', 'summary'}
    out = []
    preamble = True
    for line in lines:
        stripped = line.strip()
        if preamble:
            if stripped == '':
                continue  # skip blank preamble lines
            # If it's an h1/h2 whose text is a generic title, skip it
            heading_text = ''
            if stripped.startswith('## '):
                heading_text = stripped[3:].strip().lower()
            elif stripped.startswith('# '):
                heading_text = stripped[2:].strip().lower()
            if heading_text and any(t in heading_text for t in skip_titles):
                continue  # skip generic intro heading
            preamble = False
        out.append(line)
    return '\n'.join(out)


# ── Session state ─────────────────────────────────────────────────────────────
for k, v in [("results",{}),("running",False),("done",False),("current_step",None)]:
    if k not in st.session_state:
        st.session_state[k] = v

STEPS     = ["search","reader","writer","critic"]
STEP_META = {"search":("🔍","Search Agent"),"reader":("📄","Reader Agent"),
             "writer":("✍️","Writer Chain"), "critic":("🧐","Critic Chain")}
BADGE     = {"waiting":"· · ·","running":"● RUN","done":"✓ DONE"}

def agent_state(step):
    if step in st.session_state.results: return "done"
    if st.session_state.running and st.session_state.current_step == step: return "running"
    return "waiting"


# ══════════════════════════════════════════════════════
# SIDEBAR — logo + 4 pipeline agents only
# ══════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("""
    <div class="sb-logo">
        <div class="sb-logo-icon">🔬</div>
        <span class="sb-logo-text">ResearchMind</span>
    </div>
    <div class="sb-agents-title">Pipeline Agents</div>
    """, unsafe_allow_html=True)

    for step in STEPS:
        icon, name = STEP_META[step]
        state = agent_state(step)
        badge = BADGE[state]
        st.markdown(f"""
        <div class="sb-agent {state}">
            <div class="sb-dot {state}"></div>
            <span class="sb-agent-name">{icon} {name}</span>
            <span class="sb-badge">{badge}</span>
        </div>""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════
# MAIN CONTENT
# ══════════════════════════════════════════════════════
st.markdown("""
<div class="rm-hero">
    <div class="rm-hero-tag">✦ ResearchMind Super Agents 1.0</div>
    <div class="rm-hero-title">Smart Research: Mastering Topics<br>with Powerful AI Agents</div>
    <p class="rm-hero-sub">Four specialized agents collaborate — searching the web, scraping
    content, writing polished reports, and critically reviewing — all in real time.</p>
</div>
""", unsafe_allow_html=True)

col_inp, col_btn = st.columns([5, 1])
with col_inp:
    topic = st.text_input("Research Topic",
                          placeholder="e.g. Quantum computing breakthroughs in 2025",
                          key="topic_input")
with col_btn:
    st.markdown("<div style='height:27px'></div>", unsafe_allow_html=True)
    run_btn = st.button("🤖 Activate Agents", use_container_width=True)

st.markdown("""
<div class="rm-chips">
    <span class="rm-chip active">⬡ General</span>
    <span class="rm-chip">📄 Document</span>
    <span class="rm-chip">🖼 Slides</span>
    <span class="rm-chip">📊 Sheets</span>
    <span class="rm-chip">🤖 AI Developer</span>
</div>
""", unsafe_allow_html=True)


# ── Trigger ───────────────────────────────────────────────────────────────────
if run_btn:
    if not topic.strip():
        st.warning("Please enter a research topic first.")
    else:
        st.session_state.results      = {}
        st.session_state.running      = True
        st.session_state.done         = False
        st.session_state.current_step = "search"
        st.rerun()


# ── Pipeline ──────────────────────────────────────────────────────────────────
if st.session_state.running and not st.session_state.done:
    topic_val = st.session_state.topic_input
    results   = dict(st.session_state.results)

    if "search" not in results:
        with st.spinner("🔍 Search Agent gathering intelligence…"):
            agent = build_search_agent()
            out   = agent.invoke({"messages":[("user",
                        f"Find recent, reliable and detailed information about: {topic_val}")]})
            results["search"] = out["messages"][-1].content
        st.session_state.results      = dict(results)
        st.session_state.current_step = "reader"
        st.rerun()

    if "reader" not in results:
        with st.spinner("📄 Reader Agent scraping deep content…"):
            agent = build_reader_agent()
            out   = agent.invoke({"messages":[("user",
                        f"Based on the following search results about '{topic_val}', "
                        f"pick the most relevant URL and scrape it for deeper content.\n\n"
                        f"Search Results:\n{results['search'][:800]}")]})
            results["reader"] = out["messages"][-1].content
        st.session_state.results      = dict(results)
        st.session_state.current_step = "writer"
        st.rerun()

    if "writer" not in results:
        with st.spinner("✍️ Writer drafting the research report…"):
            raw_writer = writer_chain.invoke({
                "topic":    topic_val,
                "research": f"SEARCH RESULTS:\n{results['search']}\n\n"
                            f"DETAILED CONTENT:\n{results['reader']}",
            })
            results["writer"] = clean_writer_output(raw_writer)
        st.session_state.results      = dict(results)
        st.session_state.current_step = "critic"
        st.rerun()

    if "critic" not in results:
        with st.spinner("🧐 Critic reviewing and scoring…"):
            results["critic"] = critic_chain.invoke({"report": results["writer"]})
        st.session_state.results = dict(results)

    st.session_state.running      = False
    st.session_state.done         = True
    st.session_state.current_step = None
    st.rerun()


# ── Results ───────────────────────────────────────────────────────────────────
r = st.session_state.results

if r:
    st.markdown('<div class="rm-divider"></div>', unsafe_allow_html=True)
    st.markdown('<div class="rm-section-title">Agent Outputs</div>', unsafe_allow_html=True)

    cards = ""
    for key, label, sub in [("search","🔍 Search Agent","Web Intelligence"),
                             ("reader","📄 Reader Agent","Deep Scrape"),
                             ("writer","✍️ Writer Chain","Report Draft"),
                             ("critic","🧐 Critic Chain","Review & Score")]:
        if key in r and r[key]:
            card_raw = str(r[key])
            # Skip heading lines for the preview snippet
            preview_lines = [ln for ln in card_raw.split('\n') if ln.strip() and not ln.startswith('#')]
            snip = (preview_lines[0][:130] if preview_lines else card_raw[:130])
            snip = snip.replace('<','&lt;').replace('>','&gt;')
            cards += f"""
            <div class="rm-card">
                <div class="rm-card-tag">✓ {sub}</div>
                <div class="rm-card-title">{label}</div>
                <div class="rm-card-body">{snip}…</div>
            </div>"""
    st.markdown(f'<div class="rm-grid">{cards}</div>', unsafe_allow_html=True)

    if "search" in r:
        with st.expander("🔍 Raw Search Results"):  st.text(r["search"])
    if "reader" in r:
        with st.expander("📄 Raw Scraped Content"): st.text(r["reader"])

    st.markdown('<div class="rm-divider"></div>', unsafe_allow_html=True)

    if "writer" in r:
        st.markdown("""
        <div class="rm-report-wrap">
            <div class="rm-panel-label purple">📝 Final Research Report</div>
        </div>""", unsafe_allow_html=True)
        st.markdown(r["writer"])

        st.markdown("<div style='height:0.8rem'></div>", unsafe_allow_html=True)
        c1, c2, c3, _ = st.columns([1,1,1,2])
        with c1:
            st.download_button("⬇ Download .md", r["writer"],
                file_name=f"report_{int(time.time())}.md", mime="text/markdown")
        with c2:
            st.download_button("⬇ Download .docx", make_docx(r["writer"]),
                file_name=f"report_{int(time.time())}.docx",
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document")
        with c3:
            try:
                st.download_button("⬇ Download .pdf", make_pdf(r["writer"]),
                    file_name=f"report_{int(time.time())}.pdf", mime="application/pdf")
            except Exception:
                pass

    if "critic" in r:
        st.markdown('<div class="rm-divider"></div>', unsafe_allow_html=True)
        st.markdown("""
        <div class="rm-critic-wrap">
            <div class="rm-panel-label green">🧐 Critic Feedback & Score</div>
        </div>""", unsafe_allow_html=True)
        st.markdown(r["critic"])

st.markdown("""
<div style="font-family:'JetBrains Mono',monospace;font-size:0.6rem;color:#3d3060;
            text-align:center;padding:2.5rem 0 1rem;letter-spacing:0.12em;">
    RESEARCHMIND · MULTI-AGENT AI SYSTEM · POWERED BY LANGCHAIN + STREAMLIT
</div>
""", unsafe_allow_html=True)