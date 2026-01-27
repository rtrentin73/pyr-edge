<script lang="ts">
	import { onMount } from 'svelte';

	let talkers: any[] = [];
	let loading = true;

	onMount(async () => {
		try {
			const response = await fetch('/api/v1/stats/top-talkers?limit=10&hours=1');
			if (response.ok) {
				talkers = await response.json();
			}
		} catch (e) {
			console.error('Failed to load top talkers:', e);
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
</script>

{#if loading}
	<div class="flex justify-center py-8">
		<div class="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-500"></div>
	</div>
{:else if talkers.length === 0}
	<p class="text-gray-400 text-center py-8">No data available</p>
{:else}
	<div class="overflow-x-auto">
		<table class="min-w-full">
			<thead>
				<tr class="border-b border-gray-700">
					<th class="px-4 py-3 text-left text-sm font-medium text-gray-400">Source IP</th>
					<th class="px-4 py-3 text-left text-sm font-medium text-gray-400">Destination IP</th>
					<th class="px-4 py-3 text-right text-sm font-medium text-gray-400">Bytes</th>
					<th class="px-4 py-3 text-right text-sm font-medium text-gray-400">Packets</th>
					<th class="px-4 py-3 text-right text-sm font-medium text-gray-400">Flows</th>
				</tr>
			</thead>
			<tbody>
				{#each talkers as talker}
					<tr class="border-b border-gray-800 hover:bg-gray-700">
						<td class="px-4 py-3 text-sm font-mono">{talker.src_ip}</td>
						<td class="px-4 py-3 text-sm font-mono">{talker.dst_ip}</td>
						<td class="px-4 py-3 text-sm text-right">{formatBytes(talker.total_bytes)}</td>
						<td class="px-4 py-3 text-sm text-right">{talker.total_packets.toLocaleString()}</td>
						<td class="px-4 py-3 text-sm text-right">{talker.flow_count.toLocaleString()}</td>
					</tr>
				{/each}
			</tbody>
		</table>
	</div>
{/if}
