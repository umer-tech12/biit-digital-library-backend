
using Microsoft.EntityFrameworkCore.Migrations;

#nullable disable

namespace BIITDigitalLibrary.API.Migrations
{
    /// <inheritdoc />
    public partial class SynchronizeLegacyConstraints : Migration
    {
        /// <inheritdoc />
        protected override void Up(MigrationBuilder migrationBuilder)
        {
            // The seven legacy check constraints already exist
            // in the original database schema.
            // This migration synchronizes EF Core metadata only.
        }

        /// <inheritdoc />
        protected override void Down(MigrationBuilder migrationBuilder)
        {
            // Preserve the original database check constraints
            // when reverting this metadata-only migration.
        }
    }
}
