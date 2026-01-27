<script lang="ts">
	import '../app.css';
	import { page } from '$app/stores';
</script>

<div class="min-h-screen bg-gray-900">
	<!-- Navigation -->
	<nav class="bg-gray-800 border-b border-gray-700">
		<div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
			<div class="flex justify-between h-16">
				<div class="flex">
					<div class="flex-shrink-0 flex items-center">
						<img src="/pyr-edge.png" alt="Pyr-Edge Logo" class="h-10 w-auto mr-3" />
						<h1 class="text-2xl font-bold text-blue-500">Pyr-Edge</h1>
					</div>
					<div class="ml-10 flex items-center space-x-4">
						<a
							href="/"
							class="px-3 py-2 rounded-md text-sm font-medium transition-colors
								{$page.url.pathname === '/'
								? 'bg-gray-900 text-white'
								: 'text-gray-300 hover:bg-gray-700 hover:text-white'}"
						>
							Dashboard
						</a>
						<a
							href="/flows"
							class="px-3 py-2 rounded-md text-sm font-medium transition-colors
								{$page.url.pathname === '/flows'
								? 'bg-gray-900 text-white'
								: 'text-gray-300 hover:bg-gray-700 hover:text-white'}"
						>
							Flows
						</a>
						<a
							href="/anomalies"
							class="px-3 py-2 rounded-md text-sm font-medium transition-colors
								{$page.url.pathname === '/anomalies'
								? 'bg-gray-900 text-white'
								: 'text-gray-300 hover:bg-gray-700 hover:text-white'}"
						>
							Anomalies
						</a>
						<a
							href="/ai"
							class="px-3 py-2 rounded-md text-sm font-medium transition-colors
								{$page.url.pathname === '/ai'
								? 'bg-gray-900 text-white'
								: 'text-gray-300 hover:bg-gray-700 hover:text-white'}"
						>
							AI Query
						</a>
					</div>
				</div>
				<div class="flex items-center">
					<span class="text-sm text-gray-400">Network Flow Analysis</span>
				</div>
			</div>
		</div>
	</nav>

	<!-- Main Content -->
	<main class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
		<slot />
	</main>
</div>
