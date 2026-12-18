
import {
  LayoutDashboard,
  FolderKanban,
  Globe,
  Sparkles,
  ClipboardList,
  ShieldCheck,
  PlayCircle,
  Bug,
  Link2,
  FileBarChart,
  Settings,
} from 'lucide-react'

export const navigation = [
  {
    name: 'Dashboard',
    path: '/',
    icon: LayoutDashboard,
  },
  {
    name: 'Projects',
    path: '/projects',
    icon: FolderKanban,
  },
  {
    name: 'Website Scanner',
    path: '/scanner',
    icon: Globe,
  },
  {
    name: 'AI Generation',
    path: '/ai-generation',
    icon: Sparkles,
  },
  {
    name: 'Test Cases',
    path: '/test-cases',
    icon: ClipboardList,
  },
  {
    name: 'Review & Approval',
    path: '/review',
    icon: ShieldCheck,
  },
  {
    name: 'Test Execution',
    path: '/execution',
    icon: PlayCircle,
  },
  {
    name: 'Defect Management',
    path: '/defects',
    icon: Bug,
  },
  {
    name: 'Traceability',
    path: '/traceability',
    icon: Link2,
  },
  {
    name: 'Reports',
    path: '/reports',
    icon: FileBarChart,
  },
  {
    name: 'Settings',
    path: '/settings',
    icon: Settings,
  },
]
