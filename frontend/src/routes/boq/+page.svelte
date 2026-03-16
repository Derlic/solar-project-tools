<script lang="ts">
  import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow} from "$lib/components/ui/table";
  import { Input} from "$lib/components/ui/input";
  import { Button } from "$lib/components/ui/button";
  import { Card, CardContent, CardHeader, CardTitle} from "$lib/components/ui/card";
	import Label from "$lib/components/ui/label/label.svelte";
  import { Select, SelectContent, SelectItem, SelectTrigger } from '$lib/components/ui/select';
	import { numberProxy } from "sveltekit-superforms";
	import { nonpassive } from "svelte/legacy";

  let systemType = $state("onePhase");
  let proposedPanelQuantity = $state(0);
  let proposedPanelRating = $state(0);
  let pscdc = $state(0);
  let proposedInverterRating = $state(0);
  let dcAcRatio = $state(0);

  interface BOQItem {
    id: number;
    name: string;
    pricePerUnit: number;
    quantity: number;
    unit: string
  }

  interface Category {
    name: string;
    items: BOQItem[];
  }

  let categories: Category[] = $state([
    {
      name: "Mounting KIT",
      items: []
    },
    {
      name: "Cables & Connector",
      items: []
    },
    {
      name: "Others",
      items: []
    }
  ]);

  function addCategory(): void {
    categories.push({
      name: "New Category",
      items: []
    });
  }

  function addItemToCategory(categoryIndex : number): void {
    const newItem: BOQItem = {
      id: Date.now(),
      name: "",
      pricePerUnit: 0,
      quantity: 0,
      unit: "nos",
    };
    categories = categories.map((category, index) => 
      index === categoryIndex 
        ? { ...category, items: [...category.items, newItem] }
        : category
    );
  }

  function removeItemFromCategory(categoryIndex: number, itemId: number){
    categories = categories.map((category, index) => 
      index === categoryIndex 
        ? { ...category, items: category.items.filter(item => item.id !== itemId) }
        : category
    );
  }

  function calculateTotal(pricePerUnit: number, quantity: number): string {
    return (pricePerUnit * quantity).toFixed(2);
  }

  let grandTotal = $derived(
    categories.reduce((sum, category) => 
      sum + category.items.reduce((categorySum, item) => 
        categorySum + (item.pricePerUnit * item.quantity), 0
      ), 0
    )
  );

  let costPerKwp = $derived(
    grandTotal > 0 && pscdc > 0  
      ? grandTotal / pscdc
      : 0
  )

  $effect(() => {
    pscdc = (proposedPanelQuantity * proposedPanelRating) / 1000;
    dcAcRatio = proposedInverterRating > 0 ? pscdc / proposedInverterRating : 0;
  });
</script>

<h1 class="text-4xl font-bold mb-6 mt-7 text-center color-title">BOQ List</h1>

<div class="grid md:grid-cols-1 md:gap-4">
  <Card class="glass-card">
    <CardContent>
      <div class="overflow-x-auto">
        <Table class="w-full table-fixed">
          <TableHeader>
            <TableRow class="items-center">
              <TableHead class="w-16 color-title font-bold">No</TableHead>
              <TableHead class="w-1/3 color-title font-bold">Name of Item</TableHead>
              <TableHead class="w-24 color-title font-bold">Price per Unit</TableHead>
              <TableHead class="w-20 color-title font-bold">Quantity</TableHead>
              <TableHead class="w-22 color-title font-bold">Unit</TableHead>
              <TableHead class="w-24 color-title font-bold">Total</TableHead>
              <TableHead class="w-20 color-title font-bold">Remove</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {#each categories as category, categoryIndex}
              <!-- Category Header -->
              <TableRow class="">
                <TableCell colspan={7} class="font-bold text-center py-2 color-subtitle">
                  <Input 
                    type="text" 
                    bind:value={category.name} 
                    class="border-0 bg-transparent font-bold text-center w-full"
                  />
                </TableCell>
              </TableRow>
              
              {#each category.items as item, itemIndex}
                <TableRow class="hover:bg-muted/50">
                  <TableCell class="text-center">{itemIndex + 1}</TableCell>
                  
                  <TableCell>
                    <Input 
                      type="text" 
                      bind:value={item.name} 
                      class="border-0 bg-transparent p-1 focus:bg-background focus:border"
                    />
                  </TableCell>
                  
                  <TableCell>
                    <Input 
                      type="number" 
                      bind:value={item.pricePerUnit} 
                      class="border-0 bg-transparent p-1 focus:bg-background focus:border text-right"
                      step="0.01"
                    />
                  </TableCell>
                  
                  <TableCell>
                    <Input 
                      type="number" 
                      bind:value={item.quantity} 
                      class="border-0 bg-transparent p-1 focus:bg-background focus:border text-right"
                    />
                  </TableCell>
                  
                  <TableCell>
                    <Select bind:value={item.unit} type="single">
                      <SelectTrigger >
                        {item.unit}
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="nos">nos</SelectItem>
                        <SelectItem value="lot">lot</SelectItem>
                        <SelectItem value="meter">meter</SelectItem>
                        <SelectItem value="roll">roll</SelectItem>
                      </SelectContent>
                    </Select>
                  </TableCell>
                  
                  <TableCell class="text-left font-medium">
                    RM {calculateTotal(item.pricePerUnit, item.quantity)}
                  </TableCell>
                  
                  <TableCell>
                    <Button 
                      variant="destructive" 
                      size="sm"
                      onclick={() => removeItemFromCategory(categoryIndex, item.id)}
                    >
                      ×
                    </Button>
                  </TableCell>
                </TableRow>
              {/each}
              
              <!-- Add Item to Category Row -->
              <TableRow>
                <TableCell colspan={7} class="text-center py-2">
                  <Button 
                    variant="ghost" 
                    size="sm"
                    onclick={() => addItemToCategory(categoryIndex)}
                  >
                    + Add Item to {category.name}
                  </Button>
                </TableCell>
              </TableRow>
            {/each}
          </TableBody>
        </Table>
      </div>
      
      <!-- Action Buttons -->
      <div class="mt-4 flex justify-between">
        <Button variant="outline" onclick={addCategory}>
          + Add Category
        </Button>
        <div class="text-xl font-semibold grid grid-cols-1 mb-2">
          <div>Grand Total: RM {grandTotal.toFixed(2)}</div>
          <div>Cost Per Kwp: RM {costPerKwp.toFixed(2)}</div>
          <div>Offer: RM </div>
          <div>Margin: % </div>
          <div>Gross Profit: RM </div>
        </div>

      </div>
    </CardContent>
  </Card>

  <Card class="glass-card">
    <CardHeader class="text-2xl font-bold color-title">System Info</CardHeader>
    <CardContent>
      <div class="mb-4">
        <Label class="mb-2 color-title">System</Label>
        <Select bind:value={systemType} type="single">
          <SelectTrigger class="w-full">
            {systemType === "onePhase" ? "One Phase" : systemType === "threePhase" ? "Three Phase" : "Select system type"}
          </SelectTrigger>
          <SelectContent>
            <SelectItem class="color-subtitle" value="onePhase">One Phase</SelectItem>
            <SelectItem class="color-subtitle" value="threePhase">Three Phase</SelectItem>
          </SelectContent>
        </Select>
			</div>
      <div class="mb-4">
        <Label class="color-title">Proposed Solar Panels Quantity (units)</Label>
        <div class="flex gap-1 mt-2">
          <Input id="proposedPanelQuantity" type="number" class="w-full" bind:value={proposedPanelQuantity} />
          <Button variant="outline">-</Button>
          <Button variant="outline">+</Button>
        </div>
			</div>
      <div class="mb-4">
        <Label class="color-title">Proposed Solar Panels Rating (Wp)</Label>
        <div class="flex gap-1 mt-2">
          <Input id="proposedPanelRating" type="number" class="w-full" bind:value={proposedPanelRating}/>
          <Button variant="outline">-</Button>
          <Button variant="outline">+</Button>
        </div>
			</div>
      <div class="mb-4">
        <Label class="color-title">Proposed Solar Capacity (kWp)</Label>
        <div class="flex gap-1 mt-2">
          <Input id="pscdc" type="number" class="w-full" bind:value={pscdc}/>
          <Button variant="outline">-</Button>
          <Button variant="outline">+</Button>
        </div>
			</div>
      <div class="mb-4">
        <Label class="color-title">Proposed Inverter Rating(kWac)</Label>
        <div class="flex gap-1 mt-2">
          <Input id="proposedInverterRating" type="number" class="w-full" bind:value={proposedInverterRating}/>
          <Button variant="outline">-</Button>
          <Button variant="outline">+</Button>
        </div>
			</div>
      <div class="mb-4">
        <Label class="color-title">DC:AC Ratio</Label>
        <div class="flex gap-1 mt-2">
          <Input id="dcAcRatio" type="number" class="w-full" bind:value={dcAcRatio}/>
          <Button variant="outline">-</Button>
          <Button variant="outline">+</Button>
        </div>
			</div>
    </CardContent>
  </Card>
</div>