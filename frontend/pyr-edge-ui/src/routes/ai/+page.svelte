<script lang="ts">
	let query = '';
	let loading = false;
	let response: any = null;
	let error = '';

	async function submitQuery() {
		if (!query.trim()) return;

		loading = true;
		error = '';
		response = null;

		try {
			const res = await fetch('/api/v1/ai/query', {
				method: 'POST',
				headers: {
					'Content-Type': 'application/json'
				},
				body: JSON.stringify({ query, context: {} })
			});

			if (res.ok) {
				response = await res.json();
			} else {
				error = 'Failed to process query';
			}
		} catch (e) {
			error = `Error: ${e}`;
		} finally {
			loading = false;
		}
	}

	const exampleQueries = [
		'Show me all traffic from China in the last hour',
		'What are the top 10 IPs by bandwidth?',
		'Find traffic on port 443 from the last 24 hours',
		'Show me rejected flows from AWS',
		'What protocols are being used most?'
	];
</script>

<svelte:head>
	<title>AI Query - Pyr-Edge</title>
</svelte:head>

<div class="space-y-6">
	<div>
		<h2 class="text-3xl font-bold text-white">AI-Powered Query</h2>
		<p class="mt-1 text-sm text-gray-400">
			Ask questions about your network flows in natural language
		</p>
	</div>

	<!-- Query Input -->
	<div class="card">
		<form on:submit|preventDefault={submitQuery} class="space-y-4">
			<div>
				<label for="query" class="block text-sm font-medium text-gray-300 mb-2">
					Ask a question
				</label>
				<textarea
					id="query"
					bind:value={query}
					rows="3"
					class="w-full px-4 py-2 bg-gray-700 border border-gray-600 rounded-md text-white placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-blue-500"
					placeholder="e.g., Show me all traffic from China in the last hour"
				></textarea>
			</div>

			<button
				type="submit"
				disabled={loading || !query.trim()}
				class="btn btn-primary w-full sm:w-auto disabled:opacity-50 disabled:cursor-not-allowed"
			>
				{loading ? 'Processing...' : 'Ask Question'}
			</button>
		</form>

		<!-- Example Queries -->
		<div class="mt-6">
			<p class="text-sm text-gray-400 mb-2">Example queries:</p>
			<div class="flex flex-wrap gap-2">
				{#each exampleQueries as example}
					<button
						on:click={() => (query = example)}
						class="px-3 py-1 text-sm bg-gray-700 hover:bg-gray-600 rounded-md transition-colors"
					>
						{example}
					</button>
				{/each}
			</div>
		</div>
	</div>

	<!-- Error -->
	{#if error}
		<div class="bg-red-900 border border-red-700 text-red-200 px-4 py-3 rounded">
			{error}
		</div>
	{/if}

	<!-- Response -->
	{#if response}
		<div class="space-y-4">
			<!-- Explanation -->
			<div class="card bg-blue-900 border-2 border-blue-700">
				<h3 class="text-lg font-semibold mb-2">Explanation</h3>
				<p class="text-blue-200">{response.explanation}</p>
			</div>

			<!-- Generated SQL -->
			<div class="card">
				<h3 class="text-lg font-semibold mb-2">Generated SQL</h3>
				<pre class="bg-gray-900 p-4 rounded overflow-x-auto text-sm"><code>{response.sql}</code></pre>
			</div>

			<!-- Results -->
			<div class="card">
				<h3 class="text-lg font-semibold mb-4">
					Results ({response.results.length} rows)
				</h3>

				{#if response.results.length === 0}
					<p class="text-gray-400">No results found</p>
				{:else}
					<div class="overflow-x-auto">
						<table class="min-w-full">
							<thead>
								<tr class="border-b border-gray-700">
									{#each Object.keys(response.results[0]) as key}
										<th class="px-4 py-3 text-left text-sm font-medium text-gray-400">
											{key}
										</th>
									{/each}
								</tr>
							</thead>
							<tbody>
								{#each response.results as row}
									<tr class="border-b border-gray-800 hover:bg-gray-700">
										{#each Object.values(row) as value}
											<td class="px-4 py-3 text-sm">
												{typeof value === 'object' ? JSON.stringify(value) : value}
											</td>
										{/each}
									</tr>
								{/each}
							</tbody>
						</table>
					</div>
				{/if}
			</div>
		</div>
	{/if}
</div>
