<script lang="ts">
	import { onMount } from 'svelte';
	import StatsCard from '$lib/components/StatsCard.svelte';
	import FlowChart from '$lib/components/FlowChart.svelte';
	import TopTalkers from '$lib/components/TopTalkers.svelte';

	let stats = {
		total_flows: 0,
		total_bytes: 0,
		total_packets: 0,
		unique_src_ips: 0,
		unique_dst_ips: 0,
		by_protocol: {},
		by_action: {},
		by_source: {}
	};

	let loading = true;
	let error = '';

	onMount(async () => {
		try {
			const response = await fetch('/api/v1/stats/summary');
			if (response.ok) {
				stats = await response.json();
			} else {
				error = 'Failed to load statistics';
			}
		} catch (e) {
			error = `Error: ${e}`;
		} finally {
			loading = false;
		}
	});

	function formatBytes(bytes: number): string {
		if (bytes === 0) return '0 B';
		const k = 1024;
		const sizes = ['B', 'KB', 'MB', 'GB', 'TB'];
		const i = Math.floor(Math.log(bytes) / Math.log(k));
		return Math.round((bytes / Math.pow(k, i)) * 100) / 100 + ' ' + sizes[i];
	}

	function formatNumber(num: number): string {
		return num.toLocaleString();
	}
</script>

<svelte:head>
	<title>Pyr-Edge Dashboard</title>
</svelte:head>

<div class="space-y-6">
	<div>
		<h2 class="text-3xl font-bold text-white">Dashboard</h2>
		<p class="mt-1 text-sm text-gray-400">
			Real-time network flow analysis across AWS, Azure, and GCP
		</p>
	</div>

	{#if loading}
		<div class="flex justify-center py-12">
			<div class="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-500"></div>
		</div>
	{:else if error}
		<div class="bg-red-900 border border-red-700 text-red-200 px-4 py-3 rounded">
			{error}
		</div>
	{:else}
		<!-- Stats Overview -->
		<div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
			<StatsCard
				title="Total Flows"
				value={formatNumber(stats.total_flows)}
				icon="📊"
				color="blue"
			/>
			<StatsCard
				title="Total Bytes"
				value={formatBytes(stats.total_bytes)}
				icon="💾"
				color="purple"
			/>
			<StatsCard
				title="Unique Source IPs"
				value={formatNumber(stats.unique_src_ips)}
				icon="🌐"
				color="green"
			/>
			<StatsCard
				title="Unique Dest IPs"
				value={formatNumber(stats.unique_dst_ips)}
				icon="🎯"
				color="yellow"
			/>
		</div>

		<!-- Charts -->
		<div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
			<div class="card">
				<h3 class="text-xl font-semibold mb-4">Traffic by Protocol</h3>
				<FlowChart data={stats.by_protocol} type="pie" />
			</div>

			<div class="card">
				<h3 class="text-xl font-semibold mb-4">Traffic by Source</h3>
				<FlowChart data={stats.by_source} type="bar" />
			</div>
		</div>

		<!-- Top Talkers -->
		<div class="card">
			<h3 class="text-xl font-semibold mb-4">Top Talkers</h3>
			<TopTalkers />
		</div>

		<!-- Action Breakdown -->
		<div class="card">
			<h3 class="text-xl font-semibold mb-4">Flow Actions</h3>
			<div class="grid grid-cols-2 gap-4">
				{#each Object.entries(stats.by_action) as [action, count]}
					<div class="flex items-center justify-between p-4 bg-gray-700 rounded">
						<span class="text-lg font-medium">{action}</span>
						<span class="badge {action === 'ACCEPT' ? 'badge-success' : 'badge-danger'}">
							{formatNumber(count)}
						</span>
					</div>
				{/each}
			</div>
		</div>
	{/if}
</div>
