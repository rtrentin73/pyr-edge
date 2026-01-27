<script lang="ts">
	import { onMount } from 'svelte';

	let flows: any[] = [];
	let loading = true;
	let error = '';

	// Filters
	let srcIp = '';
	let dstIp = '';
	let protocol = '';
	let action = '';

	onMount(async () => {
		await loadFlows();
	});

	async function loadFlows() {
		loading = true;
		error = '';

		try {
			const params = new URLSearchParams();
			if (srcIp) params.append('src_ip', srcIp);
			if (dstIp) params.append('dst_ip', dstIp);
			if (protocol) params.append('protocol', protocol);
			if (action) params.append('action', action);
			params.append('limit', '50');

			const response = await fetch(`/api/v1/flows?${params.toString()}`);
			if (response.ok) {
				flows = await response.json();
			} else {
				error = 'Failed to load flows';
			}
		} catch (e) {
			error = `Error: ${e}`;
		} finally {
			loading = false;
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
</script>

<svelte:head>
	<title>Flows - Pyr-Edge</title>
</svelte:head>

<div class="space-y-6">
	<div>
		<h2 class="text-3xl font-bold text-white">Network Flows</h2>
		<p class="mt-1 text-sm text-gray-400">View and filter network flow logs</p>
	</div>

	<!-- Filters -->
	<div class="card">
		<h3 class="text-lg font-semibold mb-4">Filters</h3>
		<form on:submit|preventDefault={loadFlows} class="grid grid-cols-1 md:grid-cols-4 gap-4">
			<div>
				<label for="srcIp" class="block text-sm font-medium text-gray-300 mb-1">
					Source IP
				</label>
				<input
					id="srcIp"
					type="text"
					bind:value={srcIp}
					class="w-full px-3 py-2 bg-gray-700 border border-gray-600 rounded-md text-white placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-blue-500"
					placeholder="10.0.0.1"
				/>
			</div>

			<div>
				<label for="dstIp" class="block text-sm font-medium text-gray-300 mb-1">
					Destination IP
				</label>
				<input
					id="dstIp"
					type="text"
					bind:value={dstIp}
					class="w-full px-3 py-2 bg-gray-700 border border-gray-600 rounded-md text-white placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-blue-500"
					placeholder="192.168.1.1"
				/>
			</div>

			<div>
				<label for="protocol" class="block text-sm font-medium text-gray-300 mb-1">
					Protocol
				</label>
				<select
					id="protocol"
					bind:value={protocol}
					class="w-full px-3 py-2 bg-gray-700 border border-gray-600 rounded-md text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
				>
					<option value="">All</option>
					<option value="6">TCP (6)</option>
					<option value="17">UDP (17)</option>
					<option value="1">ICMP (1)</option>
				</select>
			</div>

			<div>
				<label for="action" class="block text-sm font-medium text-gray-300 mb-1">Action</label>
				<select
					id="action"
					bind:value={action}
					class="w-full px-3 py-2 bg-gray-700 border border-gray-600 rounded-md text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
				>
					<option value="">All</option>
					<option value="ACCEPT">ACCEPT</option>
					<option value="REJECT">REJECT</option>
				</select>
			</div>

			<div class="md:col-span-4">
				<button type="submit" class="btn btn-primary">Apply Filters</button>
				<button
					type="button"
					on:click={() => {
						srcIp = '';
						dstIp = '';
						protocol = '';
						action = '';
						loadFlows();
					}}
					class="btn bg-gray-700 hover:bg-gray-600 ml-2"
				>
					Clear
				</button>
			</div>
		</form>
	</div>

	<!-- Results -->
	<div class="card">
		<h3 class="text-lg font-semibold mb-4">Results ({flows.length})</h3>

		{#if loading}
			<div class="flex justify-center py-12">
				<div class="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-500"></div>
			</div>
		{:else if error}
			<div class="bg-red-900 border border-red-700 text-red-200 px-4 py-3 rounded">
				{error}
			</div>
		{:else if flows.length === 0}
			<p class="text-gray-400 text-center py-8">No flows found</p>
		{:else}
			<div class="overflow-x-auto">
				<table class="min-w-full">
					<thead>
						<tr class="border-b border-gray-700">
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
						{#each flows as flow}
							<tr class="border-b border-gray-800 hover:bg-gray-700">
								<td class="px-4 py-3 text-sm">{formatTimestamp(flow.timestamp)}</td>
								<td class="px-4 py-3 text-sm">
									<span class="badge bg-gray-600">{flow.source}</span>
								</td>
								<td class="px-4 py-3 text-sm font-mono">
									{flow.src_ip}:{flow.src_port}
								</td>
								<td class="px-4 py-3 text-sm font-mono">
									{flow.dst_ip}:{flow.dst_port}
								</td>
								<td class="px-4 py-3 text-sm">{flow.protocol_name || flow.protocol}</td>
								<td class="px-4 py-3 text-sm text-right">{formatBytes(flow.bytes)}</td>
								<td class="px-4 py-3 text-sm">
									<span
										class="badge {flow.action === 'ACCEPT' ? 'badge-success' : 'badge-danger'}"
									>
										{flow.action}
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
