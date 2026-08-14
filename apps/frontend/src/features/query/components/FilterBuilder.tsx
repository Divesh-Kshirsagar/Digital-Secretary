import { Plus, X } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import {
	Select,
	SelectContent,
	SelectItem,
	SelectTrigger,
	SelectValue,
} from "@/components/ui/select";

export interface FilterCondition {
	field: string;
	operator:
		| "eq"
		| "neq"
		| "in"
		| "nin"
		| "gt"
		| "gte"
		| "lt"
		| "lte"
		| "contains"
		| "not_contains";
	value: any;
}

interface FilterBuilderProps {
	filters: FilterCondition[];
	onChange: (filters: FilterCondition[]) => void;
}

export function FilterBuilder({ filters, onChange }: FilterBuilderProps) {
	const addFilter = () => {
		onChange([...filters, { field: "type", operator: "eq", value: "" }]);
	};

	const removeFilter = (index: number) => {
		onChange(filters.filter((_, i) => i !== index));
	};

	const updateFilter = (
		index: number,
		key: keyof FilterCondition,
		value: any,
	) => {
		const newFilters = [...filters];
		newFilters[index] = { ...newFilters[index], [key]: value };
		onChange(newFilters);
	};

	return (
		<div className="space-y-2 mb-4 p-4 border rounded bg-gray-50 text-sm">
			<div className="flex items-center justify-between">
				<h3 className="font-medium text-gray-700">Filters</h3>
				<Button variant="outline" size="sm" onClick={addFilter}>
					<Plus className="w-4 h-4 mr-2" />
					Add Filter
				</Button>
			</div>
			{filters.length === 0 ? (
				<p className="text-gray-500 text-xs italic">No active filters.</p>
			) : (
				<div className="space-y-2">
					{filters.map((filter, index) => (
						// biome-ignore lint/suspicious/noArrayIndexKey: Filters don't have unique IDs yet
						<div key={index} className="flex items-center space-x-2">
							<Select
								value={filter.field}
								onValueChange={(val) => {
									const newFilters = [...filters];
									newFilters[index] = {
										...newFilters[index],
										field: val || "",
										value: "",
									};
									onChange(newFilters);
								}}
							>
								<SelectTrigger className="w-[150px] h-8 text-xs">
									<SelectValue placeholder="Field" />
								</SelectTrigger>
								<SelectContent>
									<SelectItem value="type">Type</SelectItem>
									<SelectItem value="status">Status</SelectItem>
									<SelectItem value="priority">Priority</SelectItem>
									<SelectItem value="metadata.status">
										Metadata Status
									</SelectItem>
								</SelectContent>
							</Select>

							<Select
								value={filter.operator}
								onValueChange={(val) => updateFilter(index, "operator", val)}
							>
								<SelectTrigger className="w-[120px] h-8 text-xs">
									<SelectValue placeholder="Operator" />
								</SelectTrigger>
								<SelectContent>
									<SelectItem value="eq">Equals</SelectItem>
									<SelectItem value="neq">Not Equals</SelectItem>
									<SelectItem value="in">In</SelectItem>
									<SelectItem value="contains">Contains</SelectItem>
								</SelectContent>
							</Select>

							{["type", "status", "priority"].includes(filter.field) ? (
								<Select
									value={filter.value || ""}
									onValueChange={(val) => updateFilter(index, "value", val)}
								>
									<SelectTrigger className="w-[150px] h-8 text-xs">
										<SelectValue placeholder="Value" />
									</SelectTrigger>
									<SelectContent>
										{filter.field === "type" && (
											<>
												<SelectItem value="TASK">Task</SelectItem>
												<SelectItem value="REQUIREMENT">Requirement</SelectItem>
												<SelectItem value="DECISION">Decision</SelectItem>
												<SelectItem value="MEETING">Meeting</SelectItem>
												<SelectItem value="RISK">Risk</SelectItem>
												<SelectItem value="REFERENCE">Reference</SelectItem>
												<SelectItem value="NOTE">Note</SelectItem>
											</>
										)}
										{filter.field === "status" && (
											<>
												<SelectItem value="DRAFT">Draft</SelectItem>
												<SelectItem value="TODO">To Do</SelectItem>
												<SelectItem value="IN_PROGRESS">In Progress</SelectItem>
												<SelectItem value="REVIEW">Review</SelectItem>
												<SelectItem value="DONE">Done</SelectItem>
												<SelectItem value="CANCELLED">Cancelled</SelectItem>
											</>
										)}
										{filter.field === "priority" && (
											<>
												<SelectItem value="NONE">None</SelectItem>
												<SelectItem value="LOW">Low</SelectItem>
												<SelectItem value="MEDIUM">Medium</SelectItem>
												<SelectItem value="HIGH">High</SelectItem>
												<SelectItem value="URGENT">Urgent</SelectItem>
											</>
										)}
									</SelectContent>
								</Select>
							) : (
								<Input
									className="h-8 flex-1 text-xs"
									placeholder="Value"
									value={filter.value}
									onChange={(e) => updateFilter(index, "value", e.target.value)}
								/>
							)}

							<Button
								variant="ghost"
								size="icon"
								className="h-8 w-8 text-gray-400 hover:text-red-500"
								onClick={() => removeFilter(index)}
							>
								<X className="w-4 h-4" />
							</Button>
						</div>
					))}
				</div>
			)}
		</div>
	);
}
