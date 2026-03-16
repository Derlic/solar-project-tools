<script lang="ts">
  let fileInput: HTMLInputElement;
  let uploadedFile: File | null = null;

  function openFileDialog(){
    fileInput.click();
  }

  function handleFileChange(event: Event){
	const files = (event.target as HTMLInputElement).files;
	if (files && files.length > 0){
		uploadedFile = files[0];
	}
  }
</script>

  <h1 class="text-5xl font-bold mb-4 mt-7 text-center color-title">Panel Layout Optimiser UI</h1>
  <p class="text-lg mb-8 text-center">
    This tool helps you to automatically layout solar panels on a roof based on a DXF file and user-defined parameters.
  </p>

  <div class="mb-4">
    <label for="dxf-upload" class="block font-semibold mb-2">Upload a DXF file</label>
		<div class="bg-card border border-border rounded-lg flex flex-col md:flex-row items-stretch md:items-center px-3 md:px-6 py-4 md:py-6 gap-4 shadow mb-2 w-full">
			<div class="flex items-center gap-3 flex-1 min-w-0">
				<span class="text-3xl text-muted-foreground">☁️</span>
				<div class="min-w-0">
					<div class="font-medium break-words">Drag and drop file here</div>
					<div class="text-xs text-muted-foreground break-words">Limit 200MB per file • DXF</div>
				</div>
			</div>
			<input 
				id="dxf-upload" 
				type="file" accept=".dxf" 
				class="hidden" 
				bind:this={fileInput}
				on:change={handleFileChange}
			/>
			<button 
				class="bg-muted-foreground whitespace-nowrap text-card px-4 py-2 rounded font-semibold hover:bg-primary transition"
				type="button" 
				on:click={openFileDialog}
			>
				Browse files
			</button>
		</div>
</div>

	<div class="bg-muted-foreground rounded-lg px-6 py-4 mt-4">
		{#if !uploadedFile}
			<div class="font-semibold text-center flex items-center justify-center gap-2">
				<span>📁</span>
				Please upload a DXF file to get started.
			</div>
		{:else}
			<div class="font-semibold text-center flex items-center justify-center gap-2">
				<span>✅</span>
				Uploaded: {uploadedFile.name}
			</div>
		{/if}
	</div>
