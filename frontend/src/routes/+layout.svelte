<script lang="ts">
  import "../app.css";
  import { onMount } from 'svelte';
  import { Menu, ChevronRight, ChevronLeft, Moon, Sun } from 'lucide-svelte';
  import { page } from '$app/stores';

  let dark = false;
  let sidebarOpen = true;

  // Theme logic
  onMount(() => {
    if (typeof window !== 'undefined') {
      dark = localStorage.theme === 'dark' ||
        (!('theme' in localStorage) && window.matchMedia('(prefers-color-scheme: dark)').matches);
      updateTheme();

      const handleResize = () => {
        if (window.innerWidth >= 768) {
          sidebarOpen = true; // Always open on desktop
        }
      };

      handleResize(); // Run once on mount
      window.addEventListener('resize', handleResize);

      return () => {
        window.removeEventListener('resize', handleResize);
      };
    }
  });

  function toggleDark() {
    dark = !dark;
    updateTheme();
  }

  function updateTheme() {
    if (typeof window !== 'undefined') {
      if (dark) {
        document.documentElement.classList.add('dark');
        localStorage.theme = 'dark';
      } else {
        document.documentElement.classList.remove('dark');
        localStorage.theme = 'light';
      }
    }
  }

  function toggleSidebar() {
    // Only allow toggle on mobile
    if (typeof window !== 'undefined' && window.innerWidth < 768) {
      sidebarOpen = !sidebarOpen;
    }
  }

  // Sidebar navigation links
  const navLinks = [
    { name: "Home", href: "/" },
    { name: "Login", href: "/login" },
    { name: "Auto Panel Layout", href: "/auto-panel-layout" },
    { name: "BOQ List", href: "/boq"},
    { name: "Instalment Calculator", href: "/instalment-calculator" },
    { name: "Solar Quote Generator", href: "/solar-quote-generator" },
    { name: "PPA Projection", href: "/ppa-projection" },
    { name: "Instalment Projection", href: "/instalment-projection" },
    { name: "DC AC Ratio Calculator", href: "/dc-ac-ratio-calculator" },
    { name: "Peak Shaving Estimator", href: "/peak-shaving-estimator" }
  ];
</script>

<div class="flex min-h-screen ">
  <!-- Sidebar overlay for mobile only -->
  {#if sidebarOpen && typeof window !== 'undefined' && window.innerWidth < 768}
    <button
      type="button"
      class="fixed inset-0 bg-black/40 z-10 md:hidden"
      on:click={toggleSidebar}
      aria-label="Close sidebar overlay"
      style="all: unset; position: fixed; inset: 0; z-index: 10; background: rgba(0,0,0,0.4);"
      tabindex="0"
    ></button>
  {/if}

  <aside
    class={`z-20 fixed md:static top-0 left-0 h-full bg-card border-r border-border flex flex-col px-4 py-6 transition-transform duration-300
      w-72
      h-full md:h-auto
      md:translate-x-0
      ${sidebarOpen ? 'translate-x-0' : '-translate-x-full'}
    `}
    style="min-width: 16rem;"
  >
    <!-- Remove desktop collapse button - sidebar is always visible on desktop -->
    
     <!-- Mobile close button (shows only on mobile) -->
    <button
      class="md:hidden flex items-center justify-center w-8 h-8 rounded-full hover:bg-muted transition self-end mb-4"
      on:click={toggleSidebar}
      aria-label="Close sidebar"
    >
      <ChevronLeft />
    </button>

    <nav class="flex-1">
      <ul class="space-y-1">
        {#each navLinks as link}
          <li>
            <a
              href={link.href}
              class="block px-3 py-2 rounded transition font-medium
                {($page.url.pathname === link.href) 
                  ? 'bg-muted text-foreground' 
                  : 'text-muted-foreground hover:bg-muted/60 hover:text-foreground'}"
              aria-current={$page.url.pathname === link.href ? "page" : undefined}
            >
              {link.name}
            </a>
          </li>
        {/each}
      </ul>
      <hr class="my-5 border-border" />
    </nav>
  </aside>

   <!-- Hamburger menu for mobile -->
  <button
    class="z-30 fixed top-4 left-4 md:hidden bg-card border border-border rounded-full p-2 shadow hover:ring-2 hover:ring-primary transition"
    on:click={toggleSidebar}
    aria-label="Open sidebar"
    style="display: {sidebarOpen ? 'none' : 'block'}"
  >
    <Menu  color="#d1dcf0"/>
  </button>

  <!-- Main content area -->
  <main class="flex-1 relative {dark ? 'bg-space-dark' : 'bg-space-light'}">
    <button
      class="fixed top-4 right-4 bg-card border-2 border-border rounded-full p-2 shadow hover:ring-2 hover:ring-primary transition"
      on:click={toggleDark}
      aria-label="Toggle dark mode"
    >
      {#if dark}
        <span class="text-xl"><Moon class="stroke-none" fill="#d1dcf0"/></span>
      {:else}
        <span class="text-xl"><Sun /></span>
      {/if}
    </button>
    <div class="w-full max-w-full overflow-x-hidden px-4 py-10 md:max-w-4xl md:mx-auto">
      <slot {dark}/>
    </div>
  </main>
</div>