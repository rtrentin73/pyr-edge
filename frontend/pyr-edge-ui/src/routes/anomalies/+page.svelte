<script lang="ts">
	import { onMount } from 'svelte';

	let anomalies: any[] = [];
	let summary: any = null;
	let loading = true;
	let error = '';
	let threshold = 0.8;

	onMount(async () => {
		await Promise.all([loadAnomalies(), loadSummary()]);
	});

	async function loadAnomalies() {
		loading = true;
		error = '';

		try {
			const response = await fetch(
				`/api/v1/anomalies?threshold=${threshold}&hours=24&limit=50`
			);
			if (response.ok) {
				anomalies = await response.json();
			} else {
				error = 'Failed to load anomalies';
			}
		} catch (e) {
			error = `Error: ${e}`;
		} finally {
			loading = false;
		}
	}

	async function loadSummary() {
		try {
			const response = await fetch('/api/v1/anomalies/summary?hours=24');
			if (response.ok) {
				summary = await response.json();
			}
		} catch (e) {
			console.error('Failed to load summary:', e);
		}
	}

	function formatTimestamp(ts: string): string {
		return new Date(ts).toLocaleString();
	}

	function formatBytes(bytes: number): string {
		if (bytes === 0) return '0 B';
		const k = 1024;
		const sizes = ['B', 'KB', 'MB', 'GB'];
		const i = Math.floor(Math.log(bytes) / Math.log(k));
		return Math.round((bytes / Math.pow(k, i)) * 100) / 100 + ' ' + sizes[i];
	}

	function getScoreColor(score: number): string {
		if (score >= 0.9) return 'badge-danger';
		if (score >= 0.8) return 'badge-warning';
		return 'badge-success';
	}
</script>

<svelte:head>
	<title>Anomalies - Pyr-Edge</title>
</svelte:head>

<div class="space-y-6">
	<div>
		<h2 class="text-3xl font-bold text-white">Anomaly Detection</h2>
		<p class="mt-1 text-sm text-gray-400">
			AI-detected anomalous network flows requiring investigation
		</p>
	</div>

	<!-- Summary Cards -->
	{#if summary}
		<div class="grid grid-cols-1 md:grid-cols-4 gap-6">
			<div class="card bg-red-900 border-2 border-red-700">
				<p class="text-sm text-red-200">Total Anomalies</p>
				<p class="text-3xl font-bold text-white mt-2">{summary.total_anomalies}</p>
			</div>
			<div class="card bg-yellow-900 border-2 border-yellow-700">
				<p class="text-sm text-yellow-200">Avg Score</p>
				<p class="text-3xl font-bold text-white mt-2">
					{summary.avg_score.toFixed(2)}
				</p>
			</div>
			<div class="card bg-purple-900 border-2 border-purple-700">
				<p class="text-sm text-purple-200">Unique Sources</p>
				<p class="text-3xl font-bold text-white mt-2">{summary.unique_src_ips}</p>
			</div>
			<div class="card bg-blue-900 border-2 border-blue-700">
				<p class="text-sm text-blue-200">Unique Destinations</p>
				<p class="text-3xl font-bold text-white mt-2">{summary.unique_dst_ips}</p>
			</div>
		</div>
	{/if}

	<!-- Threshold Filter -->
	<div class="card">
		<h3 class="text-lg font-semibold mb-4">Filters</h3>
		<form on:submit|preventDefault={loadAnomalies} class="flex items-end gap-4">
			<div>
				<label for="threshold" class="block text-sm font-medium text-gray-300 mb-1">
					Score Threshold: {threshold}
				</label>
				<input
					id="threshold"
					type="range"
					min="0.5"
					max="1.0"
					step="0.05"
					bind:value={threshold}
					class="w-64"
				/>
			</div>
			<button type="submit" class="btn btn-primary">Apply</button>
		</form>
	</div>

	<!-- Anomaly List -->
	<div class="card">
		<h3 class="text-lg font-semibold mb-4">Detected Anomalies ({anomalies.length})</h3>

		{#if loading}
			<div class="flex justify-center py-12">
				<div class="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-500"></div>
			</div>
		{:else if error}
			<div class="bg-red-900 border border-red-700 text-red-200 px-4 py-3 rounded">
				{error}
			</div>
		{:else if anomalies.length === 0}
			<p class="text-gray-400 text-center py-8">No anomalies detected</p>
		{:else}
			<div class="overflow-x-auto">
				<table class="min-w-full">
					<thead>
						<tr class="border-b border-gray-700">
							<th class="px-4 py-3 text-left text-sm font-medium text-gray-400">Score</th>
							<th class="px-4 py-3 text-left text-sm font-medium text-gray-400">Time</th>
							<th class="px-4 py-3 text-left text-sm font-medium text-gray-400">Source</th>
							<th class="px-4 py-3 text-left text-sm font-medium text-gray-400">Src IP:Port</th>
							<th class="px-4 py-3 text-left text-sm font-medium text-gray-400">Dst IP:Port</th>
							<th class="px-4 py-3 text-left text-sm font-medium text-gray-400">Protocol</th>
							<th class="px-4 py-3 text-right text-sm font-medium text-gray-400">Bytes</th>
							<th class="px-4 py-3 text-left text-sm font-medium text-gray-400">Action</th>
						</tr>
					</thead>
					<tbody>
						{#each anomalies as anomaly}
							<tr class="border-b border-gray-800 hover:bg-gray-700">
								<td class="px-4 py-3 text-sm">
									<span class="badge {getScoreColor(anomaly.anomaly_score)}">
										{anomaly.anomaly_score.toFixed(2)}
									</span>
								</td>
								<td class="px-4 py-3 text-sm">{formatTimestamp(anomaly.timestamp)}</td>
								<td class="px-4 py-3 text-sm">
									<span class="badge bg-gray-600">{anomaly.source}</span>
								</td>
								<td class="px-4 py-3 text-sm font-mono">
									{anomaly.src_ip}:{anomaly.src_port}
									{#if anomaly.src_country}
										<span class="text-xs text-gray-400">({anomaly.src_country})</span>
									{/if}
								</td>
								<td class="px-4 py-3 text-sm font-mono">
									{anomaly.dst_ip}:{anomaly.dst_port}
									{#if anomaly.dst_country}
										<span class="text-xs text-gray-400">({anomaly.dst_country})</span>
									{/if}
								</td>
								<td class="px-4 py-3 text-sm">{anomaly.protocol_name || anomaly.protocol}</td>
								<td class="px-4 py-3 text-sm text-right">{formatBytes(anomaly.bytes)}</td>
								<td class="px-4 py-3 text-sm">
									<span
										class="badge {anomaly.action === 'ACCEPT'
											? 'badge-success'
											: 'badge-danger'}"
									>
										{anomaly.action}
									</span>
								</td>
							</tr>
						{/each}
					</tbody>
				</table>
			</div>
		{/if}
	</div>
</div>
