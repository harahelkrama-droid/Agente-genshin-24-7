import { useState } from 'react';
import {
  Activity,
  ArrowUpRight,
  Bell,
  BookOpen,
  Check,
  Clock3,
  Gift,
  Github,
  KeyRound,
  LockKeyhole,
  RefreshCw,
  ShieldCheck,
  Sparkles,
  TriangleAlert,
} from 'lucide-react';
import './index.css';

type Tab = 'overview' | 'setup' | 'security';

const steps = [
  {
    number: '01',
    title: 'Guarde as credenciais em Secrets',
    text: 'No GitHub, abra Settings → Secrets and variables → Actions e crie os quatro secrets listados abaixo. Nunca os coloque no código nem neste painel.',
    icon: KeyRound,
  },
  {
    number: '02',
    title: 'Ative o agente',
    text: 'Confirme que o workflow “Agente Autônomo Genshin Impact” está ativo na aba Actions. O agendamento consulta as fontes a cada hora.',
    icon: Github,
  },
  {
    number: '03',
    title: 'Faça uma execução de teste',
    text: 'Na aba Actions, escolha o workflow e use “Run workflow”. Confira o log e o arquivo historico_codigos.json para acompanhar os resultados.',
    icon: RefreshCw,
  },
];

const secrets = [
  ['LTUID', 'ID numérico da conta HoYoLAB'],
  ['LTOKEN', 'Cookie de sessão HoYoLAB'],
  ['COOKIE_TOKEN', 'Cookie de resgate HoYoverse'],
  ['GENSHIN_UID', 'UID do personagem/conta no Genshin Impact'],
];

export default function App() {
  const [tab, setTab] = useState<Tab>('overview');
  const [copied, setCopied] = useState(false);

  async function copyNames() {
    try {
      await navigator.clipboard.writeText(secrets.map(([name]) => name).join('\n'));
      setCopied(true);
      window.setTimeout(() => setCopied(false), 1800);
    } catch {
      setCopied(false);
    }
  }

  return (
    <main className="shell">
      <aside className="sidebar">
        <a className="brand" href="#inicio" aria-label="Recompensas Genshin, início">
          <span className="brand-mark"><Sparkles size={20} /></span>
          <span><strong>TEYVAT</strong><small>REWARD WATCH</small></span>
        </a>
        <div className="side-label">PAINEL</div>
        <nav className="nav-list" aria-label="Navegação principal">
          <button className={tab === 'overview' ? 'nav-item active' : 'nav-item'} onClick={() => setTab('overview')}><Activity size={17} /> Visão geral</button>
          <button className={tab === 'setup' ? 'nav-item active' : 'nav-item'} onClick={() => setTab('setup')}><BookOpen size={17} /> Configuração</button>
          <button className={tab === 'security' ? 'nav-item active' : 'nav-item'} onClick={() => setTab('security')}><ShieldCheck size={17} /> Segurança</button>
        </nav>
        <div className="sidebar-spacer" />
        <div className="sidebar-note"><span className="pulse" /> Automação via GitHub Actions <small>Verificação horária configurada</small></div>
        <div className="sidebar-footer">FERRAMENTA NÃO OFICIAL<br />Não afiliada à HoYoverse</div>
      </aside>

      <section className="main-area" id="inicio">
        <header className="topbar">
          <div className="breadcrumb">GENSHIN IMPACT <span>/</span> CENTRAL DE RECOMPENSAS</div>
          <a className="repo-link" href="https://github.com/harahelkrama-droid/Agente-genshin-24-7" target="_blank" rel="noreferrer"><Github size={16} /> Repositório <ArrowUpRight size={14} /></a>
        </header>

        <div className="content">
          {tab === 'overview' && <>
            <div className="hero">
              <div className="hero-copy">
                <div className="eyebrow"><span className="eyebrow-dot" /> SEU COMPANHEIRO DE TEYVAT</div>
                <h1>Não deixe nenhuma<br /><em>recompensa para trás.</em></h1>
                <p>O agente procura códigos públicos de Genshin Impact, tenta resgatá-los na sua conta e mantém um histórico para evitar tentativas repetidas.</p>
                <button className="primary-button" onClick={() => setTab('setup')}>Configurar meu agente <ArrowUpRight size={16} /></button>
              </div>
              <div className="hero-art" aria-hidden="true">
                <div className="orbit orbit-one" /><div className="orbit orbit-two" />
                <div className="crystal"><div className="crystal-inner" /></div>
                <div className="spark spark-a">✦</div><div className="spark spark-b">✧</div><div className="spark spark-c">✦</div>
                <div className="art-caption">UM OLHO ATENTO<br /><span>EM CADA REGIÃO DE TEYVAT</span></div>
              </div>
            </div>

            <div className="section-heading"><div><span className="eyebrow muted">STATUS DO SISTEMA</span><h2>Seu agente, em resumo</h2></div><div className="status-chip"><span className="status-dot" /> Pronto para configurar</div></div>
            <div className="metric-grid">
              <article className="metric-card"><div className="metric-icon gold"><Clock3 size={18} /></div><div className="metric-label">FREQUÊNCIA</div><div className="metric-value">A cada hora</div><div className="metric-foot">Agendamento do GitHub Actions</div></article>
              <article className="metric-card"><div className="metric-icon blue"><Gift size={18} /></div><div className="metric-label">CÓDIGOS</div><div className="metric-value">Busca automática</div><div className="metric-foot">Fontes públicas configuradas</div></article>
              <article className="metric-card"><div className="metric-icon green"><ShieldCheck size={18} /></div><div className="metric-label">HISTÓRICO</div><div className="metric-value">Persistente</div><div className="metric-foot">Registros salvos no repositório</div></article>
            </div>

            <div className="lower-grid">
              <section className="panel checklist-panel"><div className="panel-heading"><div><span className="eyebrow muted">PRIMEIROS PASSOS</span><h3>Ative em poucos minutos</h3></div><span className="step-count">3 ETAPAS</span></div><div className="step-list">{steps.map(({ number, title, text, icon: Icon }) => <div className="step" key={number}><div className="step-icon"><Icon size={17} /></div><div><div className="step-title"><span>{number}</span>{title}</div><p>{text}</p></div></div>)}</div><button className="text-button" onClick={() => setTab('setup')}>Ver instruções completas <ArrowUpRight size={15} /></button></section>
              <section className="panel side-panel"><div className="panel-heading"><div><span className="eyebrow muted">IMPORTANTE</span><h3>Você no controle</h3></div><div className="shield-illustration"><LockKeyhole size={20} /></div></div><p>As credenciais da sua conta devem ficar somente nos <strong>GitHub Actions Secrets</strong>. Este painel não pede, recebe nem armazena cookies ou senhas.</p><div className="notice"><TriangleAlert size={16} /><span>O agendamento horário pode sofrer atrasos ou ser pausado pelo GitHub; não é um serviço de uptime garantido.</span></div><button className="text-button" onClick={() => setTab('security')}>Leia sobre segurança <ArrowUpRight size={15} /></button></section>
            </div>
            <footer className="page-footer"><span>FEITO PARA VIAJANTES · TEYVAT REWARD WATCH</span><span>O resgate depende da validade do código, região e elegibilidade da conta.</span></footer>
          </>}

          {tab === 'setup' && <div className="doc-page"><div className="eyebrow"><span className="eyebrow-dot" /> CONFIGURAÇÃO</div><h1>Deixe o agente<br /><em>pronto para partir.</em></h1><p className="doc-intro">Configure os dados no GitHub. Por segurança, não cole cookies nem senhas neste site, em issues ou em conversas.</p><section className="panel doc-panel"><div className="panel-heading"><div><span className="eyebrow muted">ETAPA 01</span><h3>Cadastre os GitHub Secrets</h3></div><KeyRound size={20} className="inline-icon" /></div><p>Abra seu repositório no GitHub e vá para <strong>Settings → Secrets and variables → Actions → New repository secret</strong>. Crie cada secret com o nome exato abaixo.</p><div className="secret-table">{secrets.map(([name, description]) => <div className="secret-row" key={name}><code>{name}</code><span>{description}</span></div>)}</div><p>Para localizar os cookies, entre na HoYoLAB no seu navegador e abra <strong>F12 → Application/Armazenamento → Cookies</strong>. Nos domínios HoYoLAB/HoYoverse, procure `ltuid_v2`, `ltoken_v2` e `cookie_token_v2` (ou os nomes antigos sem `_v2`) e copie o campo Value para o secret de nome correspondente. O UID está no jogo, no canto inferior direito.</p><button className="secondary-button" onClick={copyNames}>{copied ? <Check size={15} /> : <KeyRound size={15} />}{copied ? 'Nomes copiados' : 'Copiar nomes dos secrets'}</button><div className="notice"><LockKeyhole size={16} /><span>Faça isso apenas no seu próprio dispositivo. Não envie cookies ou senha no chat nem os grave no histórico Git. Você configura uma vez; as execuções horárias reutilizam os Secrets. Se os cookies expirarem, será preciso atualizá-los manualmente.</span></div></section><section className="panel doc-panel"><div className="panel-heading"><div><span className="eyebrow muted">ETAPA 02</span><h3>Execute o primeiro teste</h3></div><RefreshCw size={20} className="inline-icon" /></div><p>Na aba <strong>Actions</strong>, selecione “Agente Autônomo Genshin Impact” e clique em “Run workflow”. O workflow agendado executa a cada hora. Veja a execução para conferir se as credenciais estão válidas.</p><p className="subtle-copy">O histórico <code>historico_codigos.json</code> registra códigos e resultados. Ele não deve conter cookies, tokens ou sua senha.</p></section><button className="text-button" onClick={() => setTab('overview')}>← Voltar à visão geral</button></div>}

          {tab === 'security' && <div className="doc-page"><div className="eyebrow"><span className="eyebrow-dot" /> SEGURANÇA E LIMITES</div><h1>Proteja sua<br /><em>conta de viajante.</em></h1><p className="doc-intro">Cookies de sessão são credenciais sensíveis — trate-os como uma senha.</p><section className="panel doc-panel"><h3><LockKeyhole size={18} className="inline-icon" /> Onde guardar as credenciais</h3><ul className="security-list"><li>Guarde os valores exclusivamente em GitHub Actions Secrets no seu repositório privado e confiável.</li><li>Não os coloque em arquivos, commits, logs, capturas de tela, chats ou no navegador deste painel.</li><li>Se um cookie for exposto, encerre as sessões/renove os cookies nas configurações da conta.</li><li>O agente usa uma biblioteca comunitária e interfaces não oficiais para efetuar resgates; não há garantia da HoYoverse de disponibilidade ou compatibilidade.</li></ul></section><section className="panel doc-panel"><h3><Bell size={18} className="inline-icon" /> O que esperar</h3><ul className="security-list"><li>O cron do GitHub Actions é uma verificação horária, não um processo contínuo nem garantia de execução exata no minuto marcado.</li><li>Alguns códigos expiram rapidamente, podem já ter sido usados, ou não ser válidos para sua região/conta.</li><li>Desafios de segurança, limites de requisição, mudanças no site e cookies expirados podem impedir o resgate automático.</li><li>Confira periodicamente a aba Actions e o histórico. O agente não consegue garantir que nenhuma recompensa será perdida.</li></ul></section><div className="notice wide-notice"><TriangleAlert size={17} /><span>Projeto independente e não afiliado, endossado ou aprovado pela HoYoverse. Use por sua conta e risco e respeite os termos aplicáveis.</span></div><button className="text-button" onClick={() => setTab('overview')}>← Voltar à visão geral</button></div>}
        </div>
      </section>
    </main>
  );
}
