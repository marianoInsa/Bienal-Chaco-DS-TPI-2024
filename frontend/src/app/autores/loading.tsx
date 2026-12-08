import { LoadingStatus } from "@/components/ui/loading-status";
import { AuthorCardSkeleton } from "@/components/skeletons/ContentSkeletons";

export default function Loading() {
  return (
    <div className="container mx-auto p-4 sm:p-6 lg:p-8">
      <LoadingStatus message="Cargando autores..." />
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4 sm:gap-6">
        {Array.from({ length: 8 }).map((_, index) => (
          <AuthorCardSkeleton key={index} />
        ))}
      </div>
    </div>
  );
}
